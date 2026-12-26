# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The far bank for the menu's map: northern Almada and Cacilhas, far/cache/almada-*.json (OpenStreetMap) -> far/data/map-south.json, the same keys and path data as menu/map.json
(outlines in half metres, x east, y south): land, block, green, square, rail, tram, road, street, plus names, spots and edge. Only to look at: nobody walks there except at Cristo Rei.
uv run -q --with numpy --with scipy --with "shapely>=2.1" python far/south.py [picture.png]
With the name of a small city (small.py) in front, luz or alvalade: the map round that stadium -> far/data/map-<name>.json; without it the little map was empty blue there."""

import json, math, sys
import numpy as np, shapely
from osm import HERE, kind, load, xy
from small import SMALL

BOX = (38.6635, 38.6875, -9.2050, -9.1400)  # what was downloaded: south, north, west, east
NAME = sys.argv.pop(1) if sys.argv[1:] and sys.argv[1] in SMALL else None
nodes, P, refs, T, L, A = load(f"small/{NAME}/far/cache/osm" if NAME else "almada")
s, n, w, e = BOX
area = shapely.Point(SMALL[NAME][:2]).buffer(1000) if NAME else shapely.Polygon([xy(s, w), xy(s, e), xy(n, e), xy(n, w)]).buffer(-20)  # 1000: as far as the small city's own land goes (RING in tiles.js)


def d(shapes, shut=True):  # as in menu/map.py: every step counted from the last point
    out = []
    for g in shapes:
        for r in [g.exterior, *g.interiors] if shut else [g]:
            q = np.round(np.asarray(r.coords) * [2, -2]).astype(int)
            q = q[np.r_[True, (np.diff(q, axis=0) != 0).any(1)]]
            q = q[:-1] if shut else q
            if len(q) >= (3 if shut else 2):
                out.append(f"M{q[0, 0]} {q[0, 1]}l" + " ".join(f"{a} {b}" for a, b in np.diff(q, axis=0)) + ("z" if shut else ""))
    return "".join(out).replace(" -", "-")


def flat(shapes, close=0, simple=1, least=0):
    g = shapely.union_all([shapely.make_valid(q) for q in shapes]).intersection(area)
    g = g.buffer(close, join_style="mitre").buffer(-close, join_style="mitre") if close else g
    return [q for q in shapely.get_parts(g.simplify(simple)) if q.geom_type == "Polygon" and q.area >= least]


# land: the pieces the shore cuts from the area that lie left of it, as the map draws a coast
shore = [L[i] for i, t in T.items() if t.get("natural") == "coastline" and L[i].intersects(area)]
cut = shapely.get_parts(area.difference(shapely.union_all(shore).buffer(.01)))  # a thin strip, not a line: the ends of a line miss the edge by a rounding error
land = []
for q in [] if NAME else cut:
    c = np.vstack([np.c_[k[:-1], k[1:]] for g in shore for k in [shapely.get_coordinates(g)]])
    m, v = (c[:, :2] + c[:, 2:]) / 2, c[:, 2:] - c[:, :2]
    u = np.c_[-v[:, 1], v[:, 0]] / np.maximum(np.hypot(*v.T), 1e-6)[:, None]
    if shapely.contains_xy(q, m + u * 2).sum() > shapely.contains_xy(q, m - u * 2).sum():
        land.append(q)
land = [area.simplify(1)] if NAME else flat(land, simple=1, least=400)
ground = shapely.union_all(land)
shapely.prepare(ground)
open_ = lambda t: t.get("tunnel") in (None, "no", "building_passage")
hit = lambda i: L[i].intersects(area)
lines = lambda ids: [g for g in shapely.get_parts(shapely.line_merge(shapely.MultiLineString([q for i in ids for q in shapely.get_parts(L[i].intersection(area)) if q.geom_type == "LineString"])).simplify(1)) if g.length > 12]
green = lambda t: t.get("leisure") in ("park", "garden", "pitch") or t.get("landuse") in ("grass", "forest", "meadow", "recreation_ground", "village_green") or t.get("natural") in ("wood", "scrub", "grassland", "heath")
big = lambda t: t.get("highway", "").removesuffix("_link") in ("motorway", "trunk", "primary", "secondary")
out = {
    "land": d(land),
    "block": d(flat([g.buffer(0) for t, g in A.values() if "building" in t and g.intersects(area) and t.get("man_made") != "pier"], close=4, least=60)),
    "green": d(flat([g for t, g in A.values() if green(t)], simple=2, least=150)),
    "square": d(flat([g for t, g in A.values() if t.get("place") == "square" or t.get("highway") == "pedestrian"], least=60)),
    "rail": d(lines([i for i, t in T.items() if t.get("railway") == "rail" and open_(t) and not t.get("service") and hit(i)]), False),
    "tram": d(lines([i for i, t in T.items() if t.get("railway") in ("tram", "light_rail") and open_(t) and hit(i)]), False),
    "road": d(lines([i for i, t in T.items() if big(t) and open_(t) and hit(i)]), False),
    "street": d(lines([i for i, t in T.items() if kind(t) in ("car", "walk", "steps") and not big(t) and t.get("highway") != "service" and hit(i)]), False),
}
RANK = {"motorway": 0, "trunk": 0, "primary": 0, "secondary": 0, "tertiary": 1, "pedestrian": 1}
best = {}  # name -> its longest straight piece: [name, rank, x, y, angle, metres]
for i, t in T.items():
    if not t.get("name") or kind(t) is None or not hit(i) or t["name"].startswith(("Ciclovia", "Pista", "Repsol")):
        continue
    for g in shapely.get_parts(L[i].simplify(3)):
        c = shapely.get_coordinates(g)
        k = np.hypot(*np.diff(c, axis=0).T).argmax()
        v, m = c[k + 1] - c[k], (c[k] + c[k + 1]) / 2
        room = float(np.hypot(*v))
        if room >= 18 and room > best.get(t["name"], (0,) * 6)[5] and area.contains(shapely.Point(m)):
            best[t["name"]] = [t["name"], RANK.get(t["highway"].removesuffix("_link"), 2), round(float(m[0]), 1), round(float(m[1]), 1), round(math.degrees(math.atan2(v[1], v[0])), 1), round(room)]
out["names"] = sorted(best.values(), key=lambda q: (q[1], -q[5]))
spots = {}
for t, g in A.values():
    sort = "garden" if t.get("leisure") in ("park", "garden") else "square" if t.get("place") == "square" else None
    if sort and t.get("name") and g.area > max(300, spots.get(t["name"], (0,) * 5)[4]) and area.contains(c := g.representative_point()):
        spots[t["name"]] = [t["name"], sort, round(c.x), round(c.y), round(g.area)]
out["spots"] = sorted(spots.values(), key=lambda q: -q[4])
if NAME:  # one stands in there: the pitch shows, not only the dark block of the stadium. No edge: the menu's big map does not go that far
    pitch = shapely.union_all([g for t, g in A.values() if t.get("leisure") == "pitch"])
    out["block"] = d(flat([g.buffer(0).difference(pitch) for t, g in A.values() if "building" in t and g.intersects(area)], close=1, least=60))
else:
    out["edge"] = [[round(x), round(y)] for x, y in area.exterior.coords[:-1]]
OUT = HERE / f"data/map-{NAME or 'south'}.json"
OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print(round(sum(g.area for g in land) / 1e6, 2), "km2 of land;", {k: len(v) for k, v in out.items()}, OUT.stat().st_size >> 10, "KB")
assert NAME or ground.contains(shapely.Point(-4080, -2950)) or ground.distance(shapely.Point(-4080, -2950)) < 100, "Cristo Rei stands in the river"
if sys.argv[1:]:
    from matplotlib.path import Path  # noqa: only for a look
    import matplotlib.pyplot as plt

    f, a = plt.subplots(figsize=(13, 8))
    for g in land: a.fill(*g.exterior.xy, "#ddd")
    for c_, k in (("#9b8", green), ("#b98", lambda t: "building" in t)):
        for t, g in A.values():
            if k(t):
                for q in shapely.get_parts(g):
                    if q.geom_type == "Polygon": a.fill(*q.exterior.xy, c_)
    a.set_aspect("equal"); a.set_xlim(area.bounds[0], area.bounds[2]); a.set_ylim(area.bounds[1], area.bounds[3]); f.savefig(sys.argv[1], dpi=80)
