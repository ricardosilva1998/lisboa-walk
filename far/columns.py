# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain columns under a footbridge that hangs in the air, added to finished ground tiles; no ground moves. python far/columns.py <far folder, changed in place>   (run once, on tiles without columns)"""
import gzip, json, pathlib, struct, sys
import numpy as np, shapely
from osm import load

WAYS, EVERY, HALF = [702182774, 702182773, 702182775, 702182776], 15, 0.3  # gallery of the cruise terminal; how the real one stands was not looked up
F = pathlib.Path(sys.argv[1])
D = json.loads((F / "data/index.json").read_text())
STONE, ROAD = D["kinds"].index("stone"), {D["kinds"].index(k) for k in ("asphalt", "sett", "tram", "tram_up", "rail", "ballast")}


def read(t):
    b = gzip.decompress((F / f"tiles/{t[0]}.tile").read_bytes())
    h = struct.unpack_from("<I", b)[0]
    j = json.loads(b[4 : 4 + h])
    n, m, o = j["n"], j["m"], 4 + h
    v = np.zeros(n, [("p", "<u2", 4), ("n", "i1", 2), ("k", "u1"), ("d", "u1")])
    for f, T, w, at in (("p", "<u2", 4, 0), ("n", "i1", 2, 8), ("k", "u1", 1, 10), ("d", "u1", 1, 11)):
        v[f] = np.frombuffer(b, T, w * n, o + at * n).reshape(v[f].shape)
    return j, v, np.frombuffer(b, "<u4" if n > 65535 else "<u2", m, o + 12 * n).reshape(-1, 3).astype(int)


LINES = load("osm", "east")[4]
lines = {i: LINES[i] for i in WAYS}
box = shapely.box(*shapely.union_all(list(lines.values())).bounds).buffer(5)
tiles = {t[0]: (t, *read(t)) for t in D["tiles"] if box.intersects(shapely.box(t[1], t[2], t[1] + 256, t[2] + 256))}
X, K, W = [], [], []
for t, j, v, i in tiles.values():
    q = v["p"][i] * [0.01, 0.01, 0.004, 1] + [t[1] - 128, t[2] - 128, -20, 0]
    X.append(q[:, :, :3]), K.append(v["k"][i[:, 0]]), W.append(np.concatenate([[r[0]] * r[3] for r in j["runs"]]).astype(str))
X, K, W = map(np.concatenate, (X, K, W))
a = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
up = np.abs(a[:, 2]) > 1e-3
X, K, W, a = X[up], K[up], W[up], a[up]
deck, tree = W == str(WAYS[0]), shapely.STRtree(shapely.polygons(X[:, :, :2]))


def under(p):  # lowest side of the deck, height and kind of the ground
    r = tree.query(shapely.Point(p), "intersects")
    z = X[r, 0, 2] - ((p - X[r, 0, :2]) * a[r, :2]).sum(1) / a[r, 2]
    if not deck[r].any() or deck[r].all():
        return None
    g = r[~deck[r]][np.argmax(z[~deck[r]])]
    return z[deck[r]].min(), z[~deck[r]].max(), K[g]


posts = []
for l in lines.values():
    for s in np.arange(EVERY / 2, l.length, EVERY):
        for off in (0, 2, -2, 4, -4, 6, -6):  # beside a road or rail, not on it
            c = np.array(l.interpolate(np.clip(s + off, 0, l.length)).coords[0])
            u = under(c)
            if u and u[2] not in ROAD and u[0] - u[1] > 1.5 and all(np.hypot(*(c - q[0])) > 5 for q in posts):
                e = np.array(l.interpolate(min(s + 0.5, l.length)).coords[0]) - l.interpolate(max(s - 0.5, 0)).coords[0]
                posts.append((c, e / np.hypot(*e), u[1] - 0.3, u[0] + 0.05))
                break
print(len(posts), "columns, heights", sorted({round(float(q[3] - q[2]), 1) for q in posts}))
by = {}
for q in posts:
    k = next(k for k, (t, *_) in tiles.items() if t[1] <= q[0][0] < t[1] + 256 and t[2] <= q[0][1] < t[2] + 256)
    by.setdefault(k, []).append(q)
for k, qs in by.items():
    t, j, v, i = tiles[k]
    at = next(n for n, r in enumerate(j["runs"]) if r[0] == WAYS[0] and r[1] == STONE)
    new, tris = [], []
    for c, e, lo, hi in qs:
        r = c + HALF * np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) @ np.array([e, [-e[1], e[0]]])
        for p, q in zip(r, np.roll(r, -1, 0)):
            w = np.zeros(4, v.dtype)
            w["p"] = np.round([[(x - t[1] + 128) * 100, (y - t[2] + 128) * 100, (z + 20) * 250, 4 * 8191] for x, y, z in ((*p, lo), (*q, lo), (*q, hi), (*p, hi))])
            d = (q - p) / np.hypot(*(q - p))
            w["n"], w["k"] = np.round(np.array([d[1], -d[0]]) * 127), STONE
            tris += [[len(v) + len(new) * 4 + n for n in f] for f in ((0, 1, 2), (0, 2, 3))]
            new.append(w)
    end = j["runs"][at][2] + j["runs"][at][3]
    i, v = np.concatenate([i[:end], tris, i[end:]]), np.concatenate([v, *new])
    j["runs"] = [[*r[:2], r[2] + (len(tris) if n > at else 0), r[3] + (len(tris) if n == at else 0), *r[4:]] for n, r in enumerate(j["runs"])]
    if j.get("stay"):  # numbers of triangles (cutlines.py): those behind the columns move on
        cut = [q for a, k in j["stay"] for q in ([[a, end - a], [end, a + k - end]] if a < end < a + k else [[a, k]])]
        j["stay"] = [[a + (len(tris) if a >= end else 0), k] for a, k in cut]
    j |= {"n": len(v), "m": i.size, "far": j["far"] + len(tris)}
    head = json.dumps(j, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    raw = struct.pack("<I", len(head)) + head + b"".join(v[f].tobytes() for f in "pnkd") + i.astype("<u4" if len(v) > 65535 else "<u2").tobytes()
    (F / f"tiles/{k}.tile").write_bytes(gzip.compress(raw, 9, mtime=0))
    t[5], t[6] = len(v), len(i)
(F / "data/index.json").write_text(json.dumps(D, separators=(",", ":"), ensure_ascii=False))
