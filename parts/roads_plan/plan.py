# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The road plan of one piece, for city's scripts: parts/roads_plan/<piece>.json (format: FORMAT.md). What is not in it, far/build.py takes from the map as always.
uv run -q --with numpy --with "shapely>=2.1" --with rasterio --with pyproj python parts/roads_plan/plan.py saldanha"""

import collections, functools, json, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon
from spots import AREA, CARS, E, FOOT, HERE, P, W, over, under, xy

sys.path.insert(0, str(HERE.parents[1] / "tools"))
import height as laser
from map import back
from osm import number, width

PIECES = {"saldanha": [(-1110.1, 2371.5), (541.1, 1831.8), (1162.5, 3732.8), (-488.7, 4272.5)], "campo_grande": [(-488.7, 4272.5), (1162.5, 3732.8), (1500, 5480), (-600, 6130)], "luz": [(-488.7, 4272.5), (-555.5, 5387.0), (-1950, 5880), (-2870, 5880), (-2870, 5050.9)], "fontes": [(-420, 1700), (-120, 1560), (110, 1960), (-190, 2100)]}  # from city; the first side is the edge to what stands already. The two with the stadiums: proposed by the road team, 25 December; they take the place of the small round cities. "fontes": a stretch of today's city, only to try things
HIGH, COVER = 4.8, 5.6  # clear height of a tunnel; floor to street above, at least
STEEP = 0.09  # steepest ramp inside a tunnel
CLASS = lambda i: W[i][0]["highway"].removesuffix("_link")


TILES = {}


def height(x, y):  # tools/height.py's (ground, top), but every laser tile is read once and only where the points lie
    import rasterio

    if not TILES:
        for f in sorted(laser.DIR.glob("M??-2m-*.tif")):
            with rasterio.open(f) as d:
                TILES[f] = (f.name[:3], d.bounds, d.res, d.nodata, d.height, d.width)
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    lat, lon = back(x, y)
    e, n = laser.TO_GRID.transform(lon, lat)
    out = {"MDT": np.full(x.shape, np.nan), "MDS": np.full(x.shape, np.nan)}
    for f, (kind, b, res, none, h, w) in TILES.items():
        i = np.isnan(out[kind]) & (e >= b.left) & (e < b.right) & (n > b.bottom) & (n <= b.top)
        if i.any():
            v = grid(f)[((b.top - n[i]) / res[1]).astype(int), ((e[i] - b.left) / res[0]).astype(int)].astype(float)
            out[kind][i] = np.where(v == none, np.nan, v - 10.3)
    return out["MDT"], out["MDS"]


@functools.lru_cache(None)
def grid(f):
    import rasterio

    with rasterio.open(f) as d:
        return d.read(1)


def along(g, step=4):  # points in the middle of every step, and the unit vector to the left
    s = np.arange(step / 2, max(g.length, step * 0.75), step).clip(0, g.length)
    p, a, b = (shapely.get_coordinates(shapely.line_interpolate_point(g, np.clip(s + o, 0, g.length))) for o in (0, -0.5, 0.5))
    d = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-6)[:, None]
    return p, np.column_stack([-d[:, 1], d[:, 0]])


def first(p, n, tree, limit, skip=None):  # distance along each ray to the first line it meets; skip: this line does not count
    r = shapely.linestrings(np.stack([p + n * 0.6, p + n * limit], 1))
    a, b = tree.query(r, "intersects")
    if skip is not None:
        a, b = a[b != skip], b[b != skip]
    w = np.full(len(p), np.inf)
    np.minimum.at(w, a, shapely.distance(shapely.points(p[a]), shapely.intersection(r[a], tree.geometries[b])))
    return w


def widths(ids, kerbs, blocks, everywhere):  # way -> (left, right, pavement left, pavement right): from the way's line to the kerbs that the map draws. Only where it draws them
    KT, BT, ids_ = shapely.STRtree(kerbs), shapely.STRtree(blocks), list(everywhere)
    CT = shapely.STRtree([W[i][2] for i in ids_])
    at = {i: k for k, i in enumerate(ids_)}
    out = {}
    for i in ids:
        t, _, g = W[i]
        lim = 14 if CLASS(i) in ("motorway", "trunk", "primary", "secondary") else 9
        p, n = along(g)
        k, twin, room = [], [], []
        for e in (1, -1):
            a, c = first(p, e * n, KT, lim), first(p, e * n, CT, 2 * lim, at[i])
            a[a > c] = np.inf  # that kerb belongs to the road beside this one
            k.append(float(np.median(a[np.isfinite(a)])) if np.isfinite(a).mean() >= 0.4 else None)
            twin.append(float(np.median(c[np.isfinite(c)])) if np.isfinite(c).mean() >= 0.4 else np.inf)
            b = first(p, e * n, BT, 30)
            room.append(float(np.median(b[np.isfinite(b)])) if np.isfinite(b).mean() >= 0.4 else None)
        if k == [None, None]:
            continue
        lo, hi = width(t)
        if None in k:  # one kerb is known: the other side is what the usual width leaves, at most half way to the road beside
            s = k.index(None)
            rest = (lo if max(lo, k[1 - s]) == lo else hi) - k[1 - s]
            k[s] = float(np.clip(rest, 1.5, max(1.5, min(lim, twin[s] / 2 - 0.3, (room[s] or 99) - 1.2))))
        if not 2.4 <= sum(k) <= 24:
            continue
        out[i] = (*k, *(None if room[s] is None or room[s] - k[s] < 0.5 else room[s] - k[s] for s in (0, 1)))
    return out


def tubes(piece):  # roads below ground: chains of map tunnels -> floor from the laser's open ramps at both ends. Where the ground is no higher than the road, only something crosses above it
    dig = [i for i in CARS if under(W[i][0]) and W[i][2].intersects(piece) and W[i][0]["highway"] != "service" and W[i][0].get("covered") != "colonnade"]  # a colonnade: the street below the stadium's upper floor, open at its side
    starts = collections.defaultdict(list)
    for i in dig:
        starts[W[i][1][0]].append(i)
    after = {i: starts[W[i][1][-1]][0] for i in dig if starts[W[i][1][-1]]}
    out, flat, bad = {}, [], []
    first_ = [i for i in dig if i not in after.values()]
    rest = [i for i in dig if i in after.values()]
    for i in first_ + rest:  # rest: what no chain took, behind a fork; by then its neighbours have their heights
        if i in out or i in flat:
            continue
        c = [i]
        while c[-1] in after and after[c[-1]] not in c and after[c[-1]] not in out and after[c[-1]] not in flat:
            c.append(after[c[-1]])
        g = LineString([q for n, j in enumerate(c) for q in list(W[j][2].coords)[n > 0 :]])
        s = np.arange(0, g.length + 1, 2).clip(0, g.length)
        q = shapely.get_coordinates(shapely.line_interpolate_point(g, s))
        roof = height(*q.T)[0]  # the ground above
        mouth = []
        for n in (W[c[0]][1][0], W[c[-1]][1][-1]):  # the road outside, 5 to 15 m before the mouth: its height carried on to the mouth
            known = [out[j][0 if W[j][1][0] == n else -1][2] for j in out if n in (W[j][1][0], W[j][1][-1])]
            if known:
                mouth.append(known[0])
                continue
            nx = [j for j in CARS if j not in c and not under(W[j][0]) and n in (W[j][1][0], W[j][1][-1])]
            nx.sort(key=lambda j: W[j][0].get("name") != W[c[0]][0].get("name"))
            if not nx:  # in the middle of a crossing below a bridge: the ground itself
                mouth.append(float(roof[0 if n == W[c[0]][1][0] else -1]) if any(n in W[j][1] for j in flat) else None)
                continue
            l = W[nx[0]][2] if W[nx[0]][1][0] == n else W[nx[0]][2].reverse()
            u = np.arange(4, min(16, max(l.length, 6)), 1.0)
            z = height(*shapely.get_coordinates(shapely.line_interpolate_point(l, u)).T)[0]
            f = np.polyfit(u, z, 1)
            mouth.append(float(np.median(z) - np.median(u) * np.clip(f[0], -STEEP, STEEP)))
        if None in mouth:
            bad.append(c)
            continue
        line = np.interp(s, [0, g.length], mouth)
        if np.percentile(roof - line, 60) < 2.5:
            flat += c
            continue
        z = np.minimum(line, np.where((s > 12) & (s < g.length - 12), roof - COVER, np.inf))
        z = (z + STEEP * np.abs(s[:, None] - s)).min(1)  # as high as it may be, but never steeper than STEEP
        z = np.maximum(np.maximum(z, mouth[0] - STEEP * s), mouth[1] - STEEP * (g.length - s))
        for _ in range(3):  # no kinks
            z[1:-1] = (z[:-2] + 2 * z[1:-1] + z[2:]) / 4
        thin = roof - z < COVER - 0.4
        o = 0
        for j in c:
            m = (s >= o - 1) & (s <= o + W[j][2].length + 1)
            out[j] = [[round(float(v), 2) for v in (*a, b)] for a, b in zip(q[m], z[m])]
            o += W[j][2].length
        print("tunnel", c, W[c[0]][0].get("name", "-"), f"{g.length:.0f} m, mouths {mouth[0]:.1f} {mouth[1]:.1f}, lowest {z.min():.1f}, cover {np.min((roof - z)[8:-8], initial=99):.1f} to {np.max(roof - z):.1f}, thin at {[round(float(v)) for v in s[thin]][:12]}, steepest {np.abs(np.diff(z) / 2).max():.0%}")
    return out, flat, bad


def lanes(i):  # what is painted: direction of every lane from left to right, bus lanes, arrows. Only what the map says
    t = W[i][0]
    one = t.get("oneway") in ("yes", "-1") or t.get("junction") == "roundabout"
    n = int(number(t, "lanes") or 0)
    if not n:
        return None
    rear = 0 if one else int(number(t, "lanes:backward") or (n - (number(t, "lanes:forward") or n // 2)))
    d = [-1] * rear + [1] * (n - rear)
    if t.get("oneway") == "-1":
        d = [-1] * n
    e = {"lanes": d}
    bus = t.get("psv:lanes", t.get("bus:lanes", "")).split("|")
    if len(bus) == n and "designated" in bus:
        e["bus"] = [k for k, v in enumerate(bus) if v == "designated"]
    turn = t.get("turn:lanes", "").split("|")
    if len(turn) == n and any(turn):
        e["turn"] = turn
    return e


if __name__ == "__main__":
    name = sys.argv[1]
    piece = Polygon(PIECES[name])
    seam = LineString(PIECES[name][:2])
    mine = [i for i in CARS | FOOT if W[i][2].intersects(piece)]
    blocks = [LineString(np.column_stack(xy(np.array(r)[:, 1], np.array(r)[:, 0]))) for b in HERE.glob(f"cache/blocks-{name}.json") for f in json.loads(b.read_text()) for r in f["geometry"]["rings"]]
    kerbs = [g for t, _, g in W.values() if t.get("barrier") == "kerb"]
    joint = [i for i in mine if W[i][2].intersects(seam)]
    roads = [i for i in mine if i in CARS and i not in joint and not under(W[i][0]) and not over(W[i][0]) and CLASS(i) != "living_street"]
    wide = widths(roads, kerbs, blocks, CARS)
    z, flat, bad = tubes(piece)
    ways, closed = {}, []
    for i in mine:
        t, _, g = W[i]
        e = {}
        if i in wide:
            l, r, a, b = wide[i]
            e |= {"width": round(l + r, 2), "off": round((l - r) / 2, 2)} | {k: round(min(v, 9), 2) for k, v in (("left", a), ("right", b)) if v is not None}
        if i in CARS and (v := lanes(i)):
            e |= v
        if i in z:
            e |= {"z": z[i], "high": HIGH, "width": round(width(t)[0] + 1.0, 2)}
        if i in flat:
            e["flat"] = True  # called a tunnel in the map, but only something crosses above: an open street on the ground
        if i in CARS and t.get("access", t.get("motor_vehicle")) in ("private", "no", "customers"):
            e["car"] = False
            closed.append({"way": str(i), "at": [round(v, 1) for v in g.interpolate(0.5, normalized=True).coords[0]], "why": "private in the map"})
        if e:
            ways[str(i)] = e
    for i in z:
        for q in shapely.get_parts(shapely.intersection(W[i][2], piece.exterior)):
            if q.geom_type == "Point":
                closed.append({"way": str(i), "at": [round(q.x, 1), round(q.y, 1)], "why": "tunnel goes on in the next piece"})
    for i in mine:
        if (i in FOOT or W[i][0]["highway"] == "service") and under(W[i][0]) and W[i][2].length > 12:
            q = shapely.get_coordinates(shapely.line_interpolate_point(W[i][2], np.linspace(0.2, 0.8, 7), normalized=True))
            a, _ = height(*q.T)
            e0, e1 = height(*np.array([W[i][2].coords[0], W[i][2].coords[-1]]).T)[0]
            if np.median(a) - (e0 + e1) / 2 < 1.5 and W[i][2].length < 60 and any(W[j][2].crosses(W[i][2]) for j in W if W[j][0].get("railway") == "rail" and over(W[j][0])):
                ways.setdefault(str(i), {})["flat"] = True
            else:
                closed.append({"way": str(i), "at": [round(v, 1) for v in W[i][2].interpolate(0.5, normalized=True).coords[0]], "why": "passage below ground (metro, garage or subway), not built in the first version"})
    islands = [Polygon(g.coords) for t, _, g in W.values() if g.is_closed and len(g.coords) > 3 and (t.get("barrier") == "kerb" or t.get("area:highway") == "traffic_island") and g.intersects(piece)]
    islands = [g for g in map(shapely.make_valid, islands) if g.geom_type == "Polygon" and 1.5 < g.area < 6000 and not any(CLASS(i) != "service" and W[i][2].intersection(g.buffer(-0.5)).length > 3 for i in roads if W[i][2].intersects(g))]
    joints = []
    for i in joint:
        for q in shapely.get_parts(shapely.intersection(W[i][2], seam)):
            if q.geom_type == "Point":
                joints.append({"way": str(i), "name": W[i][0].get("name", ""), "kind": W[i][0]["highway"], "at": [round(q.x, 2), round(q.y, 2), round(float(height(q.x, q.y)[0][0]), 2)]})
    # the open road before every tunnel mouth, from the mouth outward: tubes.py builds it as a trench as far as the ground is rough. "to": it ends in the next tunnel
    deep = {int(i) for i, v in ways.items() if "z" in v}
    at_node = {}
    for i in CARS:
        for n in {W[i][1][0], W[i][1][-1]}:
            at_node.setdefault(n, []).append(i)
    ramps = []
    for i in sorted(deep):
        for k in (0, -1):
            n, line, last, to = W[i][1][k], [], i, None
            if any(j in deep for j in at_node[n] if j != i) or not piece.contains(Point(P[n])):
                continue
            a, b = (P[m] for m in (W[i][1][:2][::-1] if k == 0 else W[i][1][-2:]))
            d, line = np.subtract(b, a), [P[n]]
            while LineString(line).length < 80 if len(line) > 1 else True:
                best = None
                for j in at_node.get(n, []):
                    if j == last or j in deep:
                        continue
                    r = W[j][1] if W[j][1][0] == n else W[j][1][::-1]
                    e = np.subtract(P[r[1]], P[r[0]])
                    c = d @ e / np.hypot(*d) / np.hypot(*e)
                    if c > 0.85 and (best is None or c > best[0]):
                        best = c, j, r
                if best is None:
                    break
                _, last, r = best
                line += [P[m] for m in r[1:]]
                n, d = r[-1], np.subtract(P[r[-1]], P[r[-2]])
                if to := next((j for j in at_node[n] if j in deep), None):
                    break
            if len(line) > 1 and not any(q.get("to") == i and q["way"] == to for q in ramps):  # one between two tunnels comes once
                ramps.append({"way": i, "line": [[round(v, 2) for v in c] for c in line], **({"to": to} if to else {})})
    out = {
        "edge": PIECES[name],
        "ways": ways,
        "islands": [[[round(v, 2) for v in c] for c in g.exterior.coords[:-1]] for g in islands],
        "joints": sorted(joints, key=lambda j: j["at"]),
        "closed": closed,
        "ramps": ramps,
    }
    f = HERE / f"{name}.json"
    f.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    km = lambda s: sum(shapely.intersection(W[i][2], piece).length for i in s) / 1000
    main = [i for i in roads if CLASS(i) != "service"]
    print(f"{f.name}: {f.stat().st_size >> 10} KB; {len(ways)} ways, {len(islands)} islands, {len(joints)} joints, {len(closed)} closed")
    print(f"measured width: {km(set(wide) & set(main)):.1f} of {km(main):.1f} km without service roads; lanes known {km([i for i in main if 'lanes' in ways.get(str(i), {})]):.1f} km; flat {flat}; no open end {bad}")
    assert all(np.isfinite(e.get("width", 1)) for e in ways.values()) and joints
