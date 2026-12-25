# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lines painted on the finished roads: lanes, stop lines, bus lanes, arrows, parking bays. Lies on the triangles of far/build.py and never moves them.
python3 tools/slot.py uv run -q --with numpy --with "shapely>=2.1" --with rasterio --with pyproj --with scipy python parts/roads_plan/paint.py <piece> <mesh.npz> <index.json> <out folder>
One file per ground tile, <tile>.paint, for paint.js: gzip of n strips: kind u8, points u8, width cm u8, 0; start along the line in cm u32; then x y (cm from the tile's middle, i16) and z (4 mm from -20 m, u16).
Measures from photo saldanha-739 (Avenida Fontes Pereira de Melo, 2017), by eye from perspective, about 20 %: dash and gap 2 m, 6 m solid before the stop line, arrows 2.1 m long, 5 and 17 m before it."""

import collections, gzip, json, pathlib, struct, sys
import numpy as np, shapely
from plan import CARS, CLASS, E, HERE, P, PIECES, W, number, over, under, width
from shapely import LineString, Point, Polygon

SOLID, DASH, STOP, BUS, BAY, AHEAD, LEFT, RIGHT, AHEAD_LEFT, AHEAD_RIGHT, WORD, LAMP = range(12)  # as in paint.js
WIDE = {SOLID: 0.12, DASH: 0.12, STOP: 0.4, BUS: 0.25, BAY: 2.0, WORD: 1.7, LAMP: 0.25} | dict.fromkeys((AHEAD, LEFT, RIGHT, AHEAD_LEFT, AHEAD_RIGHT), 0.9)
ARROW = {"through": AHEAD, "left": LEFT, "slight_left": LEFT, "right": RIGHT, "slight_right": RIGHT, "through;right": AHEAD_RIGHT, "through;left": AHEAD_LEFT, "left;through": AHEAD_LEFT, "right;through": AHEAD_RIGHT}


class Ground:  # height of the finished road at any point; under a bridge the level nearest to the one asked for
    def __init__(self, mesh, box):
        d = np.load(mesh, allow_pickle=True)
        t = d["X"][np.isin(d["K"], (0, 1, 2))]  # asphalt, setts, tram
        if "tube" in d.files:
            t = np.concatenate([t, d["tube"][d["tube_kind"] == 0]])
        m = (t[:, :, 0].max(1) > box[0]) & (t[:, :, 0].min(1) < box[2]) & (t[:, :, 1].max(1) > box[1]) & (t[:, :, 1].min(1) < box[3])
        t = t[m].astype(float)
        a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        n = np.cross(a, b)
        ok = np.abs(n[:, 2]) > 1e-4
        self.t, self.n = t[ok], n[ok]
        self.tree = shapely.STRtree(shapely.polygons(self.t[:, :, :2]))

    def __call__(self, p, near=None):  # nan where there is no road; near: heights of a tunnel's floor, the road above it does not count
        p = np.asarray(p, float)
        i, j = self.tree.query(shapely.points(p[:, :2]), "intersects")
        z = self.t[j, 0, 2] - ((p[i, :2] - self.t[j, 0, :2]) * self.n[j, :2]).sum(1) / self.n[j, 2]
        if near is not None:
            m = np.abs(z - near[i]) < 1.5
            i, z = i[m], z[m]
        out = np.full(len(p), np.nan)
        np.fmax.at(out, i, z)
        return out


turned = lambda a, b: abs(a[0] * b[1] - a[1] * b[0]) / max(np.hypot(*a) * np.hypot(*b), 1e-6)  # sine of the angle between two roads


def runs(ok):  # stretches of True: (first, last)
    d = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
    return list(zip(d[::2], d[1::2] - 1))


def shape(i, plan):  # half widths left and right of the way's line, and where the lanes begin: parked cars take what is left over
    e = plan["ways"].get(str(i), {})
    t = W[i][0]
    w, off = e.get("width"), e.get("off", 0)
    n = len(e.get("lanes", [])) or int(number(t, "lanes") or 0)
    known = w is not None and "z" not in e
    w = w if w is not None else width(t)[0]
    side = [0, 0]  # bays left, right
    if n and known:
        spare = w - 3.0 * n
        side = [2, 2] if spare > 3.6 else [0, 2] if spare > 1.7 else [0, 0]
    return w, off, n, side


def paint(name, mesh):
    f = HERE / f"{name}.json"
    plan = json.loads(f.read_text())
    piece = Polygon(PIECES[name])
    G = Ground(mesh, piece.buffer(30).bounds)
    mine = [i for i in CARS if W[i][2].intersects(piece) and CLASS(i) not in ("service", "living_street", "busway")]
    body = {}
    for i in mine:
        w, off, _, _ = shape(i, plan)
        g = W[i][2]
        body[i] = (shapely.offset_curve(g, off) if abs(off) > 0.05 else g).buffer(w / 2, cap_style="flat")
    arms = collections.defaultdict(list)
    for i in mine:
        for n in {W[i][1][0], W[i][1][-1], *W[i][1]}:
            arms[n].append(i)
    heading = lambda i, p: (lambda s: np.subtract(*(W[i][2].interpolate(np.clip(s + o, 0, W[i][2].length)).coords[0] for o in (4, -4))))(W[i][2].project(Point(p)))
    stops = {n["id"] for n in E if n["type"] == "node" and n.get("tags", {}).get("highway") in ("traffic_signals", "stop")}
    cross = {n["id"]: n["tags"] for n in E if n["type"] == "node" and n.get("tags", {}).get("highway") == "crossing" and n["tags"].get("crossing") not in ("unmarked", "informal", "no")}
    strips, count, deep = [], collections.Counter(), None

    def lay(kind, line, start=0.0):  # a line on the road, cut where there is no road; as few points as keep it within 1.5 cm
        if line.is_empty or line.length < 0.3:
            return
        s = np.unique(np.r_[np.arange(0, line.length, 1.0), line.length])
        p = shapely.get_coordinates(shapely.line_interpolate_point(line, s))
        z = G(p, deep[np.hypot(*(p[:, None, :2] - deep[None, :, :2]).transpose(2, 0, 1)).argmin(1), 2] if deep is not None else None)
        wall = np.flatnonzero(np.abs(np.diff(z)) > 0.4) + 1  # the road above a tunnel or the one inside: a line does not climb from one to the other
        for a, b in ((a, b) for x, y in runs(np.isfinite(z)) for c in [wall[(wall > x) & (wall <= y)]] for a, b in zip([x, *c], [*(c - 1), y])):
            while a < b:
                e = min(b, a + 60)
                q = np.column_stack([p[a : e + 1], z[a : e + 1]])
                keep = [0]
                while keep[-1] < len(q) - 1:  # the farthest point whose straight line misses nothing
                    k = keep[-1]
                    far = k + 1
                    for m in range(k + 2, len(q)):
                        u = np.linspace(0, 1, m - k + 1)[:, None]
                        d = np.abs(q[k] + u * (q[m] - q[k]) - q[k : m + 1])
                        if d[:, 2].max() > 0.015 or np.hypot(d[:, 0], d[:, 1]).max() > 0.03:
                            break
                        far = m
                    keep.append(far)
                strips.append((kind, WIDE[kind], start + s[a], q[keep]))
                count[kind] += s[e] - s[a]
                a = e

    for i in mine:
        t, nodes, g = W[i]
        if under(t) and "z" not in plan["ways"].get(str(i), {}) and not plan["ways"].get(str(i), {}).get("flat"):
            continue
        e = plan["ways"].get(str(i), {})
        deep = np.array(e["z"]) if "z" in e else None
        w, off, n, side = shape(i, plan)
        if n < 2:  # one lane or unknown: only wide two-way main roads have a line in the middle
            if not (CLASS(i) in ("primary", "secondary", "tertiary") and t.get("oneway") not in ("yes", "-1") and w > 5.5):
                continue
            n = 2
        d = e.get("lanes") or ([-1, 1] if t.get("oneway") not in ("yes", "-1") and n == 2 else [1] * n)
        lane = min(3.5, (w - sum(side)) / n)
        if lane < 2.4:
            continue
        # crossing roads: nothing is painted where they run through
        shut = shapely.union_all([body[j].buffer(0.5) for m in nodes for j in arms[m] if j != i and turned(heading(i, P[m]), heading(j, P[m])) > 0.45] or [Polygon()])
        left = off + w / 2 - side[0]  # left edge of the lanes, metres left of the way's line
        left -= max(0, (w - sum(side) - n * lane) / 2)
        curve = lambda o: shapely.offset_curve(g, o, join_style="mitre") if abs(o) > 0.02 else g
        # stop lines: at lights and at crossings in the way, on the side one comes from
        S = []
        for m in nodes:
            if m not in P or m not in stops and m not in cross:
                continue
            s = g.project(Point(P[m]))
            if m in cross and cross[m].get("crossing") != "traffic_signals" and m not in stops:
                S.append((s, False))
            else:
                S.append((s, True))
        ends = sorted({round(s) for s, _ in S if _})
        for q in (1, -1):
            ks = [k for k in range(n) if d[k] == q]
            if not ks:
                continue
            for s in ends:
                back = s - q * (3.2 if any(abs(s - x) < 4 for x, _ in S) else 1.0)
                if not 3 < back < g.length - 3:
                    continue
                c = curve(0)
                p0 = np.array(c.interpolate(back).coords[0])
                v = np.subtract(c.interpolate(min(back + 1, g.length)).coords[0], c.interpolate(max(back - 1, 0)).coords[0])
                v = v / np.hypot(*v)
                nrm = np.array([-v[1], v[0]])
                a, b = left - ks[0] * lane, left - (ks[-1] + 1) * lane
                lay(STOP, LineString([p0 + nrm * (a - 0.15), p0 + nrm * (b + 0.15)][::q]).difference(shut))
                turn = e.get("turn")
                for k in ks:
                    kind = ARROW.get((turn or ["through"] * n)[k if turn is None else (k if q == 1 else n - 1 - k)] if len(ks) > 1 or turn else "", None)
                    for far in (5, 17):
                        x = back - q * far
                        if kind is None or not 4 < x < g.length - 4 or Point(c.interpolate(x).coords[0]).within(shut):
                            continue
                        o = left - (k + 0.5) * lane
                        u = np.array(c.interpolate(x).coords[0]) + nrm * o
                        lay(kind, LineString([u - v * q * 1.05, u + v * q * 1.05]))
        # between the lanes
        zebra = [s for s, _ in S if any(abs(s - g.project(Point(P[m]))) < 0.5 for m in nodes if m in cross)]
        for k in range(1, n):
            o = left - k * lane
            c = curve(o)
            if c.geom_type != "LineString" or c.length < 2:
                continue
            bus = set(e.get("bus", []))
            kind = SOLID if d[k - 1] != d[k] and n > 2 else BUS if (k in bus) != (k - 1 in bus) else DASH
            c = c.difference(shut)
            for s in zebra:
                c = c.difference(LineString([g.interpolate(max(s - 2.4, 0)).coords[0], g.interpolate(min(s + 2.4, g.length)).coords[0]]).buffer(w, cap_style="flat"))
            near = shapely.union_all([LineString([g.interpolate(max(s - (9.5 if any(x == 1 for x in d) else 0), 0)).coords[0], g.interpolate(min(s + (9.5 if any(x == -1 for x in d) else 0), g.length)).coords[0]]).buffer(w, cap_style="flat") for s in ends if g.length > 1 and s > 1] or [Polygon()])
            for q in shapely.get_parts(c):
                if q.geom_type != "LineString":
                    continue
                if kind == DASH:
                    for r in shapely.get_parts(q.intersection(near)):
                        if r.geom_type == "LineString":
                            lay(SOLID, r)
                    q = q.difference(near)
                for r in shapely.get_parts(q):
                    if r.geom_type == "LineString":
                        lay(kind, r)
        for k in e.get("bus", []):  # the word BUS every 60 m
            o = left - (k + 0.5) * lane
            for x in np.arange(18, g.length - 6, 60):
                u, v = np.array(g.interpolate(x).coords[0]), np.subtract(g.interpolate(x + 1).coords[0], g.interpolate(x - 1).coords[0])
                v = v / np.hypot(*v)
                u = u + np.array([-v[1], v[0]]) * o
                if not Point(u).within(shut):
                    lay(WORD, LineString([u - v * d[k] * 1.3, u + v * d[k] * 1.3]))
        # bays: only where the kerb is drawn in the map and lanes leave 2 m
        for q, o in ((0, off + w / 2 - 1.0), (1, off - w / 2 + 1.0)):
            if side[q]:
                c = curve(o).difference(shut.buffer(5))
                for s in zebra:
                    c = c.difference(Point(g.interpolate(s).coords[0]).buffer(7 + w / 2))
                for r in shapely.get_parts(c):
                    if r.geom_type == "LineString" and r.length > 6:
                        lay(BAY, r if q else r.reverse())
    lamps = [[LAMP, WIDE[LAMP], 0.0, q] for q in ceiling(mesh, plan)]
    count["lamps"] = len(lamps)
    return first_only(strips) + lamps, count


def ceiling(mesh, plan):  # a lamp of 1.2 m every 8 m under the ceiling of every road tunnel, 4 cm below it
    d = np.load(mesh, allow_pickle=True)
    if "tube" not in d.files:
        return []
    t = d["tube"].astype(float)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    m = n[:, 2] < -0.5 * np.linalg.norm(n, axis=1).clip(1e-9)
    t, n = t[m], n[m]
    tree, out = shapely.STRtree(shapely.polygons(t[:, :, :2])), []
    for e in plan["ways"].values():
        if "z" in e:
            g, z = LineString([v[:2] for v in e["z"]]), np.array([v[2] for v in e["z"]])
            for s in np.arange(4, g.length - 1, 8):
                p = shapely.get_coordinates(shapely.line_interpolate_point(g, [s - 0.6, s + 0.6]))
                i, j = tree.query(shapely.points(p), "intersects")
                h = t[j, 0, 2] - ((p[i] - t[j, 0, :2]) * n[j, :2]).sum(1) / n[j, 2]
                above = [h[(i == k) & (h > z[min(int(s / 2), len(z) - 1)] + 2)] for k in (0, 1)]
                if all(len(a) for a in above):
                    out.append(np.column_stack([p, [a.min() - 0.04 for a in above]]))
    return out


def first_only(strips):  # light and crossing are both in the map a few metres apart: only the stop line one reaches first stays, with its arrows
    S = [(n, q) for n, (k, _, _, q) in enumerate(strips) if k == STOP]
    mid = {n: q[:, :2].mean(0) for n, q in S}
    way = {n: np.array([-(q[-1, 1] - q[0, 1]), q[-1, 0] - q[0, 0]]) / np.hypot(*(q[-1, :2] - q[0, :2])) for n, q in S}  # laid from the driver's left to right: this points ahead
    gone = set()
    for n in mid:
        for m in mid:
            d = mid[n] - mid[m]
            if n != m and way[n] @ way[m] > 0.9 and 0.5 < d @ way[m] < 12 and abs(d @ [-way[m][1], way[m][0]]) < 3 and abs(strips[n][3][0, 2] - strips[m][3][0, 2]) < 1.5:
                gone.add(n)
    return [s for n, s in enumerate(strips) if n not in gone]


def write(strips, index, out):
    d = json.loads(pathlib.Path(index).read_text())
    S = d["tile"]
    at = {(x, y): i for i, x, y, *_ in d["tiles"]}
    by = collections.defaultdict(list)
    for k, w, s, q in strips:
        m = q[:, :2].mean(0)
        key = tuple(int(np.floor(v / S) * S) for v in m)  # its lower left corner
        key = key if key in at else min(at, key=lambda c: np.hypot(c[0] - m[0], c[1] - m[1]))
        by[key].append((k, w, s, q))
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    total = 0
    for key, rows in by.items():
        raw = b""
        for k, w, s, q in rows:
            raw += struct.pack("<BBBBI", k, len(q), round(w * 100), 0, round(s * 100))
            c = np.column_stack([np.round((q[:, 0] - key[0] - S / 2) * 100), np.round((q[:, 1] - key[1] - S / 2) * 100)]).astype("<i2")
            z = np.round((q[:, 2] + 20) / 0.004).astype("<u2")
            raw += b"".join(a.tobytes() + b.tobytes() for a, b in zip(c, z))
        z = gzip.compress(raw, 9, mtime=0)
        (out / f"{at[key]}.paint").write_bytes(z)
        total += len(z)
    (out / "paint.json").write_text(json.dumps({"tile": S, "tiles": [[at[k], *k] for k in sorted(by, key=lambda k: at[k])]}, separators=(",", ":")))
    return total, len(by)


if __name__ == "__main__":
    name, mesh, index, out = sys.argv[1:]
    strips, count = paint(name, mesh)
    total, n = write(strips, index, out)
    names = "solid dash stop bus bay ahead left right ahead-left ahead-right BUS".split()
    km2 = Polygon(PIECES[name]).area / 1e6
    print(f"{len(strips)} strips, {sum(len(q) for *_, q in strips)} points, {n} tiles, {total / 1e3:.1f} KB = {total / 1e6 / km2:.3f} MB a km2;", {names[k] if k in range(11) else k: round(v) for k, v in sorted(count.items(), key=str)})
    assert strips and total / 1e6 / km2 < 0.06  # a single avenue is denser than a whole district
