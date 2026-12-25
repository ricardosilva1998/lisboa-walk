# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Road tunnels as triangles, from `z`, `width`, `high` in <piece>.json.
In far/build.py, when the ground is final (this folder at the END of sys.path: it has a fetch.py and a plan.py too):
  from tubes import layout, level, tubes
  lay = layout(ROADS, G)
  ground[:] = level(lay, ground, X0, Y0); jump = ...   the scan smears the ramps over the streets beside them: here the street goes on level to the wall
  t = tubes(ROADS, G, lay)
  t["covers"]   way numbers, to be left out of the rule for tunnels up to 60 m
  t["open"]     polygons where the ground must be open (one at each mouth); ground and pavement end exactly on their edge
  t["X"]        (n, 3, 3) corners, turning left seen from inside the tunnel (portals: from the ramp); t["kind"]: asphalt or stone; t["way"]: way number
G(x, y) = finished height of the ground without the kerb, also over the tunnel. The floor meets it at the outer edge of every opening.
Test:  python3 tools/slot.py uv run -q --with numpy --with "shapely>=2.1" --with scipy python parts/roads_plan/tubes.py saldanha far/cache/small/saldanha/far/cache/graded.npz   (without the last word: on the laser's ground)"""

import json, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon

HERE = pathlib.Path(__file__).resolve().parent
KERB, STEP, LOW, THICK = 0.12, 2.0, 3.8, 0.2  # height of a kerb; metres between corners; least clear height; least roof under the ground above
along = lambda q: np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]


def even(q, step=0.5):  # x, y, z, width, ramp (1) or tunnel (0) every half metre
    s = along(q)
    at = np.unique(np.r_[np.arange(0, s[-1], step), s[-1]])
    return np.column_stack([np.interp(at, s, q[:, k]) for k in range(q.shape[1])])


def sideways(q):  # unit vectors to the left
    d = np.gradient(q[:, :2], axis=0)
    d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]
    return np.column_stack([-d[:, 1], d[:, 0]])


def across(q, G, k):  # ground at these parts of the width
    n = sideways(q)
    return np.stack([G(*(q[:, :2] + n * q[:, 3:4] * f).T) for f in k])


def chains(ways, ramps):  # tunnels one behind the other, and the open road between two of them, become one line; at a fork the straighter one goes on
    left = {i: np.array([[*c, v["width"], 0] for c in v["z"]], float) for i, v in ways.items()}
    end = lambda i, p: min((q for q in left[i][[0, -1]]), key=lambda q: np.hypot(*(q[:2] - p)))
    for r in ramps:
        if "to" in r:
            a, b, l = end(r["way"], r["line"][0]), end(r["to"], r["line"][-1]), even(np.array(r["line"], float))
            s = along(l) / along(l)[-1]
            left[-r["way"]] = np.column_stack([l, np.interp(s, [0, 1], [a[2], b[2]]), np.interp(s, [0, 1], [a[3], b[3]]), np.ones(len(l))])
    out = []
    while left:
        i = max(left, key=lambda k: (k > 0, len(left[k])))
        q, ids = left.pop(i), [i]
        while True:
            best = (0.8, None)
            for j, r in left.items():
                for flip in (0, 1):
                    for turn in (0, 1):
                        a, b = q[::-1] if flip else q, r[::-1] if turn else r
                        if np.hypot(*(a[-1, :2] - b[0, :2])) < 0.8:
                            d, e = a[-1, :2] - a[-2, :2], b[1, :2] - b[0, :2]
                            c = d @ e / np.hypot(*d) / np.hypot(*e)
                            if c > best[0]:
                                best = (c, j, a, b)
            if best[1] is None:
                break
            _, j, a, b = best
            del left[j]
            q = np.vstack([a, b[1:]])
            ids.append(j)
        out.append({"q": even(q), "ids": [k for k in ids if k > 0], "high": min(ways[k]["high"] for k in ids if k > 0)})
    return out


def band(q, a, b):  # the strip between two points of the line
    p, n, w = q[a : b + 1, :2], sideways(q)[a : b + 1], q[a : b + 1, 3:4] / 2
    keep = np.unique(np.r_[np.arange(0, len(p), int(STEP * 2)), len(p) - 1])
    return Polygon(np.vstack([(p - n * w)[keep], (p + n * w)[keep][::-1]])).buffer(0)


def runs(m):
    d = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0]))
    return list(zip(d[::2], d[1::2] - 1))


def layout(plan, G):  # the lines of the tunnels with their ramps, and the mouths
    ways = {int(i): v for i, v in plan["ways"].items() if "z" in v}
    piece, notes = Polygon(plan["edge"]).buffer(-1), []
    lines = chains(ways, plan["ramps"])
    for c in lines:  # cut at the edge of the piece: there the last wall closes it
        keep = np.flatnonzero(shapely.contains_xy(piece, *c["q"][:, :2].T))
        c["q"], c["cut"] = c["q"][keep[0] : keep[-1] + 1], [keep[0] > 0, keep[-1] < len(c["q"]) - 1]
        for back in (0, 1):  # into a piece that stands: to the edge itself, and open
            if c["cut"][back] and (go := [t for t in plan.get("through", []) if np.hypot(*(c["q"][-back, :2] - t[:2])) < 4]):
                t = min(go, key=lambda t: np.hypot(*(c["q"][-back, :2] - t[:2])))
                end = np.array([[*t, *c["q"][-back, 3:]]])
                c["q"] = np.vstack([c["q"], end] if back else [end, c["q"]])
        c["long"] = [c["q"][max(a - 24, 0) : b + 25] for a, b in runs(c["q"][:, 4] > 0.5) if b > a]  # ramps long enough to have been smeared by the scan, and 12 m of the tunnel behind them
    room = [c["q"][:, 3].copy() for c in lines]
    for n, c in enumerate(lines):  # two tunnels side by side share the room between their lines
        for m, o in enumerate(lines):
            l, p = LineString(o["q"][:, :2]), shapely.points(c["q"][:, :2])
            d = shapely.distance(l, p)
            if m == n or d.min() < 1.2:  # they cross or fork
                continue
            near = np.hypot(*(c["q"][:, None, :2] - o["q"][None, :, :2]).transpose(2, 0, 1)).argmin(1)
            same = np.abs((sideways(c["q"]) * sideways(o["q"])[near]).sum(1)) > 0.94
            room[n] = np.where(same, np.minimum(room[n], np.maximum(d - 0.1, 3.2)), room[n])
    for c, w in zip(lines, room):
        w = np.array([w[max(k - 10, 0) : k + 11].min() for k in range(len(w))])
        c["q"][:, 3] = np.convolve(np.pad(w, 10, "edge"), np.ones(21) / 21, "valid")
    mouths, group = [], list(range(len(lines)))
    whole = [LineString(c["q"][:, :2]) for c in lines]
    for n, c in enumerate(lines):
        for back in (0, 1):
            q = c["q"][::-1] if back else c["q"]
            if c["cut"][back]:
                continue
            fork = [m for m, l in enumerate(whole) if m != n and l.distance(Point(q[0, :2])) < 1.2]
            if fork:
                group = [group[fork[0]] if g == group[n] else g for g in group]
                continue
            r = min((r for r in plan["ramps"] if "to" not in r), key=lambda r: np.hypot(*(np.array(r["line"][0]) - q[0, :2])))
            r = even(np.array([[*p, 0, q[0, 3], 1] for p in r["line"]], float))  # outward
            far = [np.inf]
            for m, o in enumerate(lines):
                if m == n:
                    continue
                d, z = shapely.distance(LineString(o["q"][:, :2]), shapely.points(r[:, :2])), o["q"][:, 2]
                if o.get("ramped") and len(k := np.flatnonzero(d < 0.6)) and k[0] > 4:  # both come out on the same road: this one ends where the other's ramp lies already
                    k = k[0]
                    r = r[: k + 1][::-1].copy()
                    near = np.hypot(*(o["q"][:, None, :2] - r[None, :, :2]).transpose(2, 0, 1)).argmin(0)
                    m0 = min(np.flatnonzero(d[: k + 1][::-1] < (o["q"][0, 3] + r[0, 3]) / 2).max(), k - 4)  # where the two roads touch they have one height
                    r[:, 2] = np.r_[z[near[: m0 + 1]], np.linspace(z[near[m0]], q[0, 2], k + 1 - m0)[1:]]
                    q = np.vstack([r[:-1], q])
                    c["q"], c["ramped"] = q[::-1] if back else q, True
                    group = [group[m] if g == group[n] else g for g in group]
                    far = None
                    break
                k = np.flatnonzero(d < (o["q"][0, 3] + r[0, 3]) / 2 + 1)
                k = k[(k > 8) & (d[8] > d[k[0]] + 1 if len(k) else False)] if len(k) else k  # it runs into the other tunnel's room, for example over it: the ramp ends before
                far += [k[0] - 2] if len(k) else []
            if far is None:
                continue
            if min(far) < len(r):
                r = r[: int(min(far)) + 1]
            t = np.arange(len(r)) * 0.5
            top = np.max(across(r, G, [-0.5 - 4 / r[0, 3], 0.5 + 4 / r[0, 3]]) - np.median(across(r, G, np.linspace(-0.3, 0.3, 5)), axis=0), axis=0)
            street = top[min(20, len(r) - 1)] > 2.5 and top.min() < 0.5  # a ramp between walls in a street: high beside it at the mouth, level with it at its end. Else the road lies in a cutting and goes on level
            g = across(r, G, np.linspace(-0.54, 0.54, 11) if street else np.linspace(-0.42, 0.42, 11))
            mid = np.median(g[3:8], axis=0)
            rough = np.abs(g - mid).max(0)
            rough = np.maximum(rough, np.r_[rough[2:], rough[-1:], rough[-1:]])  # and still so a metre farther
            steep = np.abs(mid - q[0, 2]) / np.maximum(t, 0.5)
            here = (t >= 2) & (top < 0.5 if street else t <= 15)
            if not street and not ((rough < 0.05) & (steep < 0.09) & here).any():
                here = t >= 2  # no even road near the tunnel: look along the whole ramp
            good = np.flatnonzero((rough < 0.05) & (steep < 0.09) & here)
            k = good[0] if len(good) else np.argmin(rough + 5 * np.maximum(steep - 0.09, 0) + 99 * ~here)
            ahead = LineString(r[k : k + 31, :2]).buffer(r[0, 3] / 2, cap_style="flat") if k < len(r) - 1 else Polygon()  # the road one drives in on
            r = r[: k + 1][::-1].copy()
            r[:, 2] = np.linspace(mid[k], q[0, 2], k + 1)
            if not len(good):
                notes.append(f"mouth of {c['ids']} at ({r[0, 0]:.0f}, {r[0, 1]:.0f}): the road before it is uneven by {rough[k] * 100:.0f} cm, slope {steep[k] * 100:.0f} %")
            q = np.vstack([r[:-1], q])
            c["q"], c["ramped"] = q[::-1] if back else q, True
            e = r[0, :2] + sideways(r)[:1] * r[0, 3] * np.array([[-0.6], [0.6]])
            mouths.append({"ids": c["ids"], "edge": LineString(e), "ramp": k * 0.5, "rough": float(rough[k]), "ahead": ahead})
            if k > 30:  # built longer than 15 m: the scan has smeared it over the streets beside it
                c["long"].append(np.vstack([r[:-1], q[len(r) - 1 : len(r) + 24]]))
    return {"ways": ways, "lines": lines, "mouths": mouths, "group": group, "notes": notes}


def level(lay, ground, X0, Y0, wide=7.0):  # the scan's ramps lie smeared over the streets beside them: over the ramp and this far beside it the ground is filled in from what lies round it
    from scipy import sparse
    from scipy.sparse.linalg import spsolve

    area = shapely.union_all([LineString(r[:, :2]).buffer(r[0, 3] / 2 + wide, cap_style="flat") for c in lay["lines"] for r in c["long"]])
    if area.is_empty:
        return ground.copy()
    area = area.difference(shapely.union_all([g for m in lay["mouths"] for g in (m["edge"].buffer(1.5), m["ahead"])]))
    b = np.array(area.bounds).round().astype(int)
    x, y = np.meshgrid(np.arange(b[0], b[2] + 1), np.arange(b[1], b[3] + 1))
    m = np.zeros(ground.shape, bool)
    m[y - Y0, x - X0] = shapely.contains_xy(area, x, y)
    m[[0, -1]] = m[:, [0, -1]] = False
    j, i = np.nonzero(m)
    no = np.full(ground.shape, -1)
    no[j, i] = np.arange(len(j))
    A, B = sparse.identity(len(j), format="csr") * 4.0, np.zeros(len(j))
    for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # every filled cell is the mean of its four neighbours
        k = no[j + dj, i + di]
        A = A - sparse.csr_matrix((np.ones((k >= 0).sum()), (np.flatnonzero(k >= 0), k[k >= 0])), A.shape)
        B += np.where(k < 0, ground[j + dj, i + di], 0)
    out = ground.copy()
    out[j, i] = spsolve(A.tocsc(), B)
    return out


def tubes(plan, G, lay):
    ways, lines, mouths, group, notes = (lay[k] for k in ("ways", "lines", "mouths", "group", "notes"))
    X, kind, way, clear, opened, used = [], [], [], [], [], Polygon()

    def put(t, k, i):
        X.append(np.asarray(t, float)), kind.extend([k] * len(t)), way.extend(i)

    def wall(a, za, b, zb, ta, tb, i):
        c = lambda p, z: np.column_stack([p, z])
        put(np.concatenate([np.stack([c(b, zb), c(a, za), c(a, ta)], 1), np.stack([c(b, zb), c(a, ta), c(b, tb)], 1)]), "stone", [*i, *i])

    built = []
    edge = LineString([*plan["edge"], plan["edge"][0]])
    doors = shapely.union_all([shapely.intersection(edge, Point(t[:2]).buffer(12)) for t in plan.get("through", [])])
    for name in sorted(set(group), key=lambda g: -max(len(lines[n]["q"]) for n in range(len(lines)) if group[n] == g)):
        mine = [lines[n] for n in range(len(lines)) if group[n] == name]
        for c in mine:
            c["fork"] = len(mine) > 1
        outer = shapely.union_all([m["edge"] for m in mouths if any(m["ids"] is c["ids"] for c in mine)])
        top, low = [], []
        for c in mine:
            q = c["q"]
            deep = across(q, G, np.linspace(-0.6, 0.6, 13)).min(0) - THICK >= q[:, 2] + LOW
            deep &= q[:, 4] < 0.5  # a ramp is open to the sky
            deep = np.convolve(~deep, np.ones(5), "same") < 0.5  # a metre more, so that no corner of the roof comes out of the ground
            for a, b in runs(deep):
                if b - a < 8:
                    deep[a : b + 1] = False
            c["deep"] = deep
            stop = [0, *(np.flatnonzero(np.diff(deep.astype(int))) + 1), len(q) - 1]
            for a, b in zip(stop, stop[1:]):
                (top if deep[a] else low).append(band(q, a, b))
        low = shapely.set_precision(shapely.union_all(low), 0.001) if low else Polygon()
        top = shapely.set_precision(shapely.union_all(top), 0.001) if top else Polygon()
        low = low.difference(used)
        top = top.difference(shapely.union_all([used, low]))
        used = shapely.union_all([used, low, top])
        path, high = [LineString(c["q"][:, :2]) for c in mine], np.array([c["high"] for c in mine])

        def floor_z(p, path=path, mine=mine, outer=outer):  # at a fork the height goes over from one road to the other
            s, d, z = shapely.points(p), [], []
            for l, c in zip(path, mine):
                d.append(shapely.distance(l, s)), z.append(np.interp(shapely.line_locate_point(l, s), along(c["q"]), c["q"][:, 2]))
            d, z = np.array(d), np.array(z)
            w = 1 / np.maximum(d, 0.05) ** 4
            z = (w * z).sum(0) / w.sum(0)
            m = shapely.dwithin(s, outer, 0.02)
            g = G(*p[m].T)
            z[m] = np.where(np.abs(g - z[m]) < 0.25, g, z[m])  # the outer edge lies on city's road, corner by corner
            return z, d.argmin(0)

        lid = lambda p, floor_z=floor_z, high=high: (lambda z, k: np.minimum(z + high[k], G(*p.T) - THICK))(*floor_z(p))
        built.append((mine, low, top, outer, floor_z, lid))
    for mine, low, top, outer, floor_z, lid in built:
        parts = [(g, r) for whole_, r in ((top, True), (low, False)) for g in shapely.get_parts(whole_) if g.geom_type == "Polygon" and g.area > 0.3]
        opened += [Polygon(g.exterior) for g, r in parts if not r]
        for g, roof in parts:
            g = shapely.segmentize(shapely.geometry.polygon.orient(g), STEP)
            t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
            turn = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])
            t = np.where((turn < 0)[:, None, None], t[:, ::-1], t)[np.abs(turn) > 1e-5]
            z, k = floor_z(t.reshape(-1, 2))
            ids = np.array([c["ids"][0] for c in mine])
            put(np.dstack([t, z.reshape(-1, 3)]), "asphalt", ids[k.reshape(-1, 3)[:, 0]])
            if roof:
                zr = lid(t.reshape(-1, 2))
                clear.append((float((zr - z).min()), *t.reshape(-1, 2)[(zr - z).argmin()].round(1).tolist()))
                put(np.dstack([t, zr.reshape(-1, 3)])[:, ::-1], "stone", ids[k.reshape(-1, 3)[:, 0]])
            for ring in [g.exterior, *g.interiors]:
                p = shapely.get_coordinates(ring)
                a, b = p[:-1], p[1:]
                m = shapely.points((a + b) / 2)
                joint = shapely.dwithin(m, low if roof else top, 0.02)
                gate = shapely.dwithin(m, doors, 0.05)
                (za, ka), (zb, _) = floor_z(a), floor_z(b)
                free = shapely.dwithin(m, outer, 0.02) & (not roof) & (G(*((a + b) / 2).T) < (za + zb) / 2 + 0.05)
                ga, gb = G(*a.T) + KERB, G(*b.T) + KERB
                ta, tb = (lid(a), lid(b)) if roof else (np.maximum(ga, za), np.maximum(gb, zb))
                if not roof:  # between two open ramps only a low wall, over the higher road
                    d = b - a
                    beyond = (a + b) / 2 + 0.3 * np.column_stack([d[:, 1], -d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-9)[:, None]
                    for other in built:
                        k = shapely.contains_xy(other[1], *beyond.T) & (other[1] is not low)
                        if k.any():
                            ta[k] = np.maximum(za[k], other[4](a[k])[0]) + 0.9
                            tb[k] = np.maximum(zb[k], other[4](b[k])[0]) + 0.9
                j = ~joint & ~free & ~gate
                wall(a[j], za[j], b[j], zb[j], ta[j], tb[j], ids[ka[j]])
                if roof:  # the portal: from the roof to the ground above, seen from the ramp
                    j = joint
                    wall(b[j], tb[j], a[j], ta[j], np.maximum(gb[j], tb[j]), np.maximum(ga[j], ta[j]), ids[ka[j]])
    X = np.concatenate(X) if X else np.zeros((0, 3, 3))
    good = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) > 1e-5
    return {
        "X": X[good],
        "kind": np.array(kind, str)[good],
        "way": np.array(way, int)[good],
        "covers": sorted(ways) + sorted({i for r in plan["ramps"] if "to" in r for i in [r["way"]]} - set(ways)),
        "open": opened,
        "mouths": mouths,
        "lines": lines,
        "notes": notes,
        "clear": min(clear, default=(99.0, 0, 0)),
    }


if __name__ == "__main__":
    name = sys.argv[1]
    if len(sys.argv) > 2:
        graded = pathlib.Path(sys.argv[2]).resolve()
        sys.path.insert(0, str(graded.parents[1]))
        from ground import X0, Y0, sample  # the piece's own copy: it knows where its raster lies

        ground = next(iter(np.load(graded).values()))
    else:  # before city has built the piece: the laser's ground
        from scipy.ndimage import map_coordinates
        from plan import PIECES, height

        b = np.array(Polygon(PIECES[name]).buffer(30).bounds).round().astype(int)
        X0, Y0 = b[:2]
        x, y = np.meshgrid(np.arange(X0, b[2]), np.arange(Y0, b[3]))
        ground = height(x.ravel(), y.ravel())[0].reshape(x.shape)
        sample = lambda a, x, y: map_coordinates(a, [y - Y0, x - X0], order=1, mode="nearest")

    def G(x, y):  # as in far/build.py: at a wall either the ground above or the ground below, nothing between
        x, y = np.asarray(x, float), np.asarray(y, float)
        a, b = np.floor(y - Y0).astype(int).clip(0, len(ground) - 2), np.floor(x - X0).astype(int).clip(0, ground.shape[1] - 2)
        four = np.array([ground[a, b], ground[a + 1, b], ground[a, b + 1], ground[a + 1, b + 1]])
        near = ground[np.round(y - Y0).astype(int).clip(0, len(ground) - 1), np.round(x - X0).astype(int).clip(0, ground.shape[1] - 1)]
        return np.where(np.ptp(four, axis=0) > 0.9, near, sample(ground, x, y))

    plan = json.loads((HERE / f"{name}.json").read_text())
    lay, before = layout(plan, G), ground
    ground = level(lay, ground, X0, Y0)
    j, i = np.nonzero(ground != before)
    print(f"{len(j)} m2 of ground beside and over the ramps levelled, by up to {np.abs(ground - before).max():.1f} m")
    t = tubes(plan, G, lay)
    X, kind, bad = t["X"], t["kind"], list(t["notes"])
    if not len(X):
        sys.exit(print("no road below ground in this piece: ok"))
    n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
    floor = (kind == "asphalt")
    if not (n[floor][:, 2] > 0).all():
        bad.append("floor triangles look down")
    print(f"{len(X)} triangles, {len(t['covers'])} ways, {len(t['lines'])} tubes, {len(t['open'])} openings, least clear height {t['clear'][0]:.2f} m at {t['clear'][1:]}")

    def at(p, ids):  # beside it another road may lie deeper: only this one's floor counts, at a fork also the other branch
        f = floor & np.isin(t["way"], ids) if not any(c["ids"] == ids and c["fork"] for c in t["lines"]) else floor
        i, j = shapely.STRtree(shapely.polygons(X[f][:, :, :2])).query(shapely.points(p), "dwithin", 0.03)
        a, m = X[f][j], n[f][j]
        z = a[:, 0, 2] - ((p[i] - a[:, 0, :2]) * m[:, :2]).sum(1) / m[:, 2]
        out = np.full(len(p), np.nan)
        out[i] = z
        return out

    for m in t["mouths"]:
        e = shapely.get_coordinates(shapely.line_interpolate_point(m["edge"], np.linspace(0.15, 0.85, 9), normalized=True))
        d = float(np.nanmax(np.abs(at(e, m["ids"]) - G(*e.T))))
        print(f"  mouth of {m['ids']} at ({e[4][0]:.0f}, {e[4][1]:.0f}): {m['ramp']:.0f} m of ramp built, floor against city's road up to {d * 100:.1f} cm")
        if not d < 0.03:
            bad.append(f"mouth {m['ids']} ({e[4][0]:.0f}, {e[4][1]:.0f}) misses the road by {d * 100:.1f} cm")
    for c in t["lines"]:
        q = c["q"]
        slope = np.abs(np.diff(q[:, 2])) / np.maximum(np.diff(along(q)), 1e-6)
        z = at(q[2:-2:2, :2], c["ids"])
        print(f"  tube {c['ids']}: {along(q)[-1]:.0f} m, open {(~c['deep']).mean() * along(q)[-1]:.0f} m, steepest {slope.max() * 100:.0f} %, points without floor {np.isnan(z).sum()}, largest jump {np.nanmax(np.abs(np.diff(z))) * 100:.0f} cm a metre")
        if np.isnan(z).any() or np.nanmax(np.abs(np.diff(z))) > 0.25:  # the car climbs 0.27 m in 0.6 m
            bad.append(f"tube {c['ids']}: a hole or a step in the floor")
    if t["clear"][0] < 3.5:
        bad.append("lower than 3.5 m somewhere")
    size = np.linalg.norm(n, axis=1)
    side = ~floor & (np.abs(n[:, 2]) < 0.05 * size) & (size > 0.02)
    look = X[side].mean(1)[:, :2] + 0.15 * (n[side] / size[side][:, None])[:, :2]
    out = ~shapely.contains_xy(shapely.union_all(shapely.polygons(X[floor][:, :, :2]), grid_size=0.001).buffer(0.01), *look.T)
    print(f"  {side.sum()} wall triangles, {out.sum()} look away from the road")
    if out.sum() > 0.01 * side.sum():
        bad.append(f"walls look the wrong way, for example at {look[out][0].round(1).tolist()}")
    # every edge inside the shell belongs to two triangles; only the outer edge of the mouths and the tops of walls and portals are free
    v = np.round(X.reshape(-1, 3), 2)
    _, v = np.unique(v, axis=0, return_inverse=True)
    v = v.reshape(-1, 3)
    pairs, count = np.unique(np.sort(np.concatenate([v[:, [0, 1]], v[:, [1, 2]], v[:, [2, 0]]]), axis=1), axis=0, return_counts=True)
    print(f"  free edges {np.sum(count == 1)}, shared {np.sum(count == 2)}, more than two {np.sum(count > 2)}")
    np.savez_compressed(HERE / f"cache/{name}-level.npz", z=ground)
    np.savez_compressed(HERE / f"cache/{name}-tubes.npz", X=X, kind=kind, way=t["way"], open=np.array([shapely.to_wkt(g) for g in t["open"]]))
    print("\n".join("BAD " + b for b in bad) or "ok")
    sys.exit(bool(bad))
