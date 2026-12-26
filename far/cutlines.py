# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cuts the finished ground tiles along the outlines and hidden areas of all places, without moving the ground: every height stays as it is, only triangles are split.
So the city of a release can stay the same for places that are online, and still nothing is lost beside an area that a new place hides (kept() in tiles.js drops a triangle whole).
uv run -q --with numpy --with "shapely>=2.1" --with triangle python far/cutlines.py <far folder, changed in place> [parts folder] [places.json of the package]      cutlines.py --test
The third file names the places that ship: only inside their outlines does the ground go for sure, because only they bring a floor.
"""
import collections, gzip, json, pathlib, struct, sys
import numpy as np, shapely, triangle
from shapely import Polygon


def cross(a, b, p, q):  # where the edge a-b (corners x, y, z in the tiles' own steps, the lower corner first) meets the line p-q: share along the edge, or None
    d, e = b[:2] - a[:2], q - p
    n = d[0] * e[1] - d[1] * e[0]
    if abs(n) < 1e-9:
        return None
    w = p - a[:2]
    t, s = (w[0] * e[1] - w[1] * e[0]) / n, (w[0] * d[1] - w[1] * d[0]) / n
    return t if 0 < t < 1 and -1e-9 <= s <= 1 + 1e-9 else None


def on_edge(a, b, lines):  # new corners on an edge, the same from both of its sides; (share from a, x, y, z)
    turn = tuple(a) > tuple(b)
    if turn:
        a, b = b, a
    out = {}
    for p, q in lines:
        t = cross(a, b, p, q)
        if t is not None:
            c = tuple(np.round(a + (b - a) * t))
            if c[:2] != tuple(a[:2]) and c[:2] != tuple(b[:2]):
                out[c[:2]] = (1 - t if turn else t, *c)
    return sorted(out.values())


def split(tri, lines):  # tri: 3 corners x, y, z in the tiles' steps; lines: [(p, q)] -> corners, triangles, share of the three old corners in each corner; None: nothing to cut
    lines = [(p, q) for p, q in lines]
    ring, on = [], []
    for i in range(3):
        ring.append(tri[i])
        on.append(np.eye(3)[i])
        for t, *c in on_edge(tri[i], tri[(i + 1) % 3], lines):
            ring.append(np.array(c))
            on.append(np.eye(3)[i] * (1 - t) + np.eye(3)[(i + 1) % 3] * t)
    ring, on = np.array(ring, float), np.array(on)
    u, v = tri[1, :2] - tri[0, :2], tri[2, :2] - tri[0, :2]
    area = u[0] * v[1] - u[1] * v[0]
    long_ = max(np.hypot(*(tri[i, :2] - tri[i - 1, :2])) for i in range(3))
    if abs(area) < 4 * long_:  # upright, or thinner than 4 cm: slices from side to side
        if len(ring) == 3 or not long_:
            return None
        k = max(range(3), key=lambda i: np.hypot(*(tri[i, :2] - tri[i - 1, :2])))
        d = (tri[k, :2] - tri[k - 1, :2]) / long_
        s = ring[:, :2] @ d
        cuts, parts = sorted(set(np.round(s[[j for j in range(len(ring)) if on[j].max() < 1]], 0))), [list(range(len(ring)))]
        for c in cuts:
            new = []
            for q in parts:
                low, high = [j for j in q if s[j] <= c + 0.51], [j for j in q if s[j] >= c - 0.51]
                ok = len(low) > 2 and len(high) > 2 and len(set(low) & set(high)) == 2
                new += [low, high] if ok else [q]
            parts = new
        f = [(q[0], q[j], q[j + 1]) for q in parts for j in range(1, len(q) - 1)]
        return ring, np.array(f), on
    inner, g = [], Polygon(ring[:, :2])
    if not g.is_valid or not g.area:
        return None
    at = {tuple(c): i for i, c in enumerate(ring[:, :2])}
    pts, seg = [tuple(c) for c in ring[:, :2]], [(i, (i + 1) % len(ring)) for i in range(len(ring))]
    lift = np.linalg.inv(np.array([u, v]).T)

    def put(c):
        c = tuple(np.round(c))
        if c not in at:
            at[c] = len(pts)
            pts.append(c)
            inner.append(c)
        return at[c]

    box_ = Polygon(tri[:, :2])
    for p, q in lines:
        l = shapely.intersection(shapely.LineString([p, q]), box_)
        if l.geom_type != "LineString" or l.length < 1:
            continue
        ends = []
        for c in np.array(l.coords)[[0, -1]]:  # an end on the rim takes the corner that was made there
            near = min(range(len(ring)), key=lambda i: np.hypot(*(ring[i, :2] - c)))
            if np.hypot(*(ring[near, :2] - c)) < 1.5:
                ends.append(near)
            else:
                ends.append(put(c))
        if ends[0] != ends[1]:
            seg.append(tuple(sorted(ends)))
    if len(pts) == 3:
        return None
    r = triangle.triangulate({"vertices": np.array(pts), "segments": np.array(sorted(set(seg)))}, "p")
    P = r["vertices"]
    f = r.get("triangles", np.empty((0, 3), int))
    w = (P - tri[0, :2]) @ lift.T
    w = np.column_stack([1 - w.sum(1), w])
    w[: len(ring)] = on
    P3 = np.column_stack([np.round(P), np.round(w @ tri[:, 2])])
    P3[: len(ring)] = ring
    if area < 0:
        f = f[:, ::-1]
    a = P3[f]
    flat = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])
    f = f[np.abs(flat) > 0.5]
    if len(f) < 1 or abs(np.abs(flat).sum() - abs(area)) > 0.02 * abs(area) + 4 * long_:
        raise ValueError("a triangle lost area")
    return P3, f, w


def test():
    rng = np.random.default_rng(3)
    for n in range(3000):
        t = np.round(rng.uniform(0, 3000, (3, 3)))
        if n % 3 == 0:  # upright
            t[2, :2] = t[1, :2]
        lines = [(rng.uniform(0, 3000, 2), rng.uniform(0, 3000, 2)) for _ in range(rng.integers(1, 5))]
        r = split(t, lines)
        if r is None:
            continue
        P, f, w = r
        size = lambda q: np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1).sum()
        assert abs(size(P[f]) - size(t[None])) < 0.02 * size(t[None]) + 9000, (n, size(P[f]), size(t[None]))
        assert np.abs(w @ t - P).max() < 1.6 or n % 3 == 0 or min(abs(np.linalg.det(np.column_stack([t[:, :2], np.ones(3)]))), 1e9) < 4e4, (n, np.abs(w @ t - P).max())
    a, b = np.array([10.0, 20, 5]), np.array([900.0, 777, 80])
    l = [(np.array([0.0, 500]), np.array([1000.0, 300]))]
    assert [q[1:] for q in on_edge(a, b, l)] == [q[1:] for q in on_edge(b, a, l)]  # no crack between neighbours
    print("ok")


def main(folder, parts, ship):
    D = json.loads((folder / "data/index.json").read_text())
    ship = set(json.loads(ship.read_text()))
    own, hide, later = [], [], []
    for f in sorted(parts.glob("*/place.json")):
        d = json.loads(f.read_text())
        ships = f.parent.name in ship
        (own if ships and not d.get("line") else later).extend(o for o in [d.get("outline") or []] if len(o) > 2)
        if not d.get("marks"):  # marks: each hide area sits on the middle of one triangle that goes whole (alcantara/hide.py); a cut would leave the rest of it standing
            (hide if ships else later).extend(o for o in d.get("hide") or [] if len(o) > 2)
    rings = own + hide + later
    AREA = shapely.STRtree([shapely.make_valid(Polygon(o)) for o in own + hide])  # only what the page uses (app/places.js): "later" gets its lines cut, but hides nothing in this package
    seg = np.array([(a, b) for o in rings for a, b in zip(o, [*o[1:], o[0]]) if a != b], float)[:, :, :2]
    tree = shapely.STRtree(shapely.linestrings(seg))
    count = collections.Counter()
    for t in D["tiles"]:
        file = folder / f"tiles/{t[0]}.tile"
        b = gzip.decompress(file.read_bytes())
        h = struct.unpack_from("<I", b)[0]
        j = json.loads(b[4 : 4 + h])
        n, m, o = j["n"], j["m"], 4 + h
        p = np.frombuffer(b, "<u2", 4 * n, o).reshape(-1, 4)
        rest = np.frombuffer(b, "u1", 4 * n, o + 8 * n)
        nn, k, dn = rest[: 2 * n].view("i1").reshape(-1, 2), rest[2 * n : 3 * n], rest[3 * n :]
        idx = np.frombuffer(b, "<u4" if n > 65535 else "<u2", m, o + 12 * n).reshape(-1, 3).astype(int)
        org = np.array([t[1] - 128, t[2] - 128]) * 100
        A = np.column_stack([p[:, :2].astype(float) + org, p[:, 2]])  # whole centimetres of the city: neighbours in two tiles round alike
        lo, hi = A[:, :2].min(0) / 100, A[:, :2].max(0) / 100
        near = np.unique(tree.query(shapely.box(*lo, *hi), "intersects"))
        if not len(near):
            continue
        # what is an edge of the ground already needs no cut
        e = np.unique(np.sort(np.concatenate([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]]), 1), axis=0)
        E = A[e][:, :, :2] / 100
        E = E[np.hypot(*(E[:, 1] - E[:, 0]).T) > 0.05]
        et, ed = shapely.STRtree(shapely.linestrings(E)), E[:, 1] - E[:, 0]
        ed /= np.hypot(*ed.T)[:, None]
        new = []
        for i in near:
            a, c = seg[i]
            l = np.hypot(*(c - a))
            s = (np.arange(max(1, int(np.ceil(l / 0.1)))) + 0.5) / max(1, int(np.ceil(l / 0.1)))
            q, r = et.query(shapely.points(a + (c - a) * s[:, None]), "dwithin", distance=0.025)
            along = np.abs(ed[r] @ ((c - a) / l)) > 0.985
            free = np.ones(len(s), bool)
            free[q[along]] = False
            edge = np.flatnonzero(np.diff(np.r_[False, free, False]))
            for x, y in edge.reshape(-1, 2):
                if (y - x) * l / len(s) > 0.15 or len(s) == 1:
                    new.append((a + (c - a) * x / len(s), a + (c - a) * y / len(s)))
        if not new:
            continue
        new = np.array(new) * 100
        lt = shapely.STRtree(shapely.linestrings(new))
        T = A[idx]
        r_, l_ = lt.query(shapely.convex_hull(shapely.multipoints(T[:, :, :2].reshape(-1, 2), indices=np.repeat(np.arange(len(T)), 3))), "intersects")
        by = collections.defaultdict(list)
        [by[r].append(l) for r, l in zip(r_, l_)]
        add, tris, size, child, mid = [], [], n, [], []
        for i in range(len(idx)):
            got = None
            if i in by:
                try:
                    got = split(T[i], new[sorted(by[i])])
                except ValueError:
                    count["left whole"] += 1
            if got is None:
                tris.append(idx[i][None])
                continue
            P, f, w = got
            c = idx[i]
            v = np.zeros(len(P), [("p", "<u2", 4), ("n", "i1", 2), ("k", "u1"), ("d", "u1")])
            v["p"] = np.column_stack([P[:, :2] - org, P[:, 2], np.round(w @ p[c, 3].astype(float))]).clip(0, 65535)
            v["n"], v["k"], v["d"] = np.round(w @ nn[c].astype(float)).clip(-127, 127), k[c[0]], dn[c[0]]
            add.append(v)
            tris.append(f + size)
            child.append((i, len(f)))
            mid.append(P[f][:, :, :2].mean(1) / 100)
            size += len(P)
            count["cut"] += 1
            count["more"] += len(f) - 1
        if not add:
            continue
        many = np.array([len(q) for q in tris])
        start = np.r_[0, np.cumsum(many)]
        old = np.zeros(n, add[0].dtype)
        old["p"], old["n"], old["k"], old["d"] = p, nn, k, dn
        uv, back = np.unique(np.concatenate([old, *add]), return_inverse=True)
        idx = back.reshape(-1)[np.concatenate(tris)].reshape(-1)
        j["runs"] = [[r[0], r[1], int(start[r[2]]), int(start[r[2] + r[3]] - start[r[2]]), *r[4:]] for r in j["runs"]]
        # a triangle that no area hid as a whole keeps its pieces: some areas lie over ground without a floor of their own. Inside an outline the place has its floor, there it goes
        i, k = np.array(child).T
        at = np.concatenate([np.arange(start[a], start[a] + b) for a, b in child])
        q, r = AREA.query(shapely.points(np.concatenate(mid)), "within")
        hid = np.zeros(len(i), bool)
        hid[AREA.query(shapely.points(T[i][:, :, :2].mean(1) / 100), "within")[0]] = True
        same = hid[np.repeat(np.arange(len(i)), k)[q]] | (r < len(own))
        in_, gone = np.zeros(len(at), bool), np.zeros(len(at), bool)
        in_[q], gone[q[same]] = True, True
        s = np.unique(at[in_ & ~gone])
        was = [np.arange(start[t], start[t] + many[t]) for f_, l in j.pop("stay", []) for t in range(f_, f_ + l)]
        s = np.setdiff1d(np.concatenate([s, *was]), at[gone]).astype(int)
        if len(s):
            g = np.split(s, np.flatnonzero(np.diff(s) > 1) + 1)
            j["stay"] = [[int(x[0]), len(x)] for x in g]
            count["stay"] += len(s)
        used, idx = np.unique(idx, return_inverse=True)
        uv = uv[used]
        j |= {"n": len(uv), "m": len(idx), "far": int(start[j["far"]])}
        head = json.dumps(j, separators=(",", ":")).encode()
        head += b" " * (-len(head) % 4)
        raw = struct.pack("<I", len(head)) + head + b"".join(uv[f].tobytes() for f in "pnkd") + idx.astype("<u4" if len(uv) > 65535 else "<u2").tobytes()
        file.write_bytes(gzip.compress(raw, 9, mtime=0))
        t[5], t[6] = len(uv), len(idx) // 3
        count["tiles"] += 1
    (folder / "data/index.json").write_text(json.dumps(D, separators=(",", ":"), ensure_ascii=False))
    print(dict(count))


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        root, a = pathlib.Path(__file__).resolve().parents[1], sys.argv[1:]
        main(pathlib.Path(a[0]), pathlib.Path(a[1]) if len(a) > 1 else root / "parts", pathlib.Path(a[2]) if len(a) > 2 else root / "app/places.json")
