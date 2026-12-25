# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Repairs beside Sao Vicente in the cut tiles of r36, no new city build: the retaining wall north of the street straight, as in the map (way 423190028), pavement up to house and wall, grass round the pond.
uv run -q --with numpy --with "shapely>=2.1" python far/look/vicente.py <far folder>      changes tiles 33008, 33009, 34008; keeps the first state beside it in <far folder>-before; run it again after each new cut (delete that folder first)"""
import gzip, json, pathlib, shutil, struct, sys
import numpy as np, shapely
from shapely import Polygon

F = pathlib.Path(sys.argv[1]); OLD = F.parent / f"{F.name}-before"; OLD.mkdir(exist_ok=True)
ASPHALT, PAVEMENT, PATH, GREEN, BLOCK, POOL, STONE = 0, 9, 10, 11, 12, 14, 15
V = np.dtype([("p", "<u2", 4), ("n", "i1", 2), ("k", "u1"), ("d", "u1")])
index = {t[0]: t for t in json.loads((F / "data/index.json").read_text())["tiles"]}


def load(i):
    if not (OLD / f"{i}.tile").exists(): shutil.copy(F / f"tiles/{i}.tile", OLD)
    b = gzip.decompress((OLD / f"{i}.tile").read_bytes()); h = struct.unpack_from("<I", b)[0]; j = json.loads(b[4 : 4 + h]); n, m, o = j["n"], j["m"], 4 + h; v = np.zeros(n, V)
    v["p"] = np.frombuffer(b, "<u2", 4 * n, o).reshape(-1, 4); r = np.frombuffer(b, "u1", 4 * n, o + 8 * n); v["n"], v["k"], v["d"] = r[: 2 * n].view("i1").reshape(-1, 2), r[2 * n : 3 * n], r[3 * n :]
    return j, v[np.frombuffer(b, "<u4" if n > 65535 else "<u2", m, o + 12 * n).reshape(-1, 3)], np.array(index[i][1:3]) - 128.0


def save(i, j, parts):  # parts: for each old triangle what stands in its place, 0 or more triangles
    many = np.array([len(q) for q in parts]); start = np.r_[0, np.cumsum(many)]
    v, idx = np.unique(np.concatenate(parts).reshape(-1), return_inverse=True); idx = idx.reshape(-1)
    j["runs"] = [[*r[:2], int(start[r[2]]), int(start[r[2] + r[3]] - start[r[2]]), *r[4:]] for r in j["runs"]]
    if "stay" in j: j["stay"] = [[int(start[a]), int(start[a + k] - start[a])] for a, k in j["stay"] if start[a + k] > start[a]]
    j |= {"n": len(v), "m": len(idx), "far": int(start[j["far"]])}
    head = json.dumps(j, separators=(",", ":")).encode(); head += b" " * (-len(head) % 4)
    raw = struct.pack("<I", len(head)) + head + b"".join(v[f].tobytes() for f in "pnkd") + idx.astype("<u4" if len(v) > 65535 else "<u2").tobytes()
    (F / f"tiles/{i}.tile").write_bytes(gzip.compress(raw, 9, mtime=0)); print(i, "corners", len(v), "triangles", len(idx) // 3, "was", len(many))


def xyz(t, org): return np.concatenate([t["p"][..., :2] * 0.01 + org, t["p"][..., 2:3] * 0.004 - 20], -1)


def made(q, kind, org, like, normal=None):  # triangles as x, y, z -> as in the tile, seen from above or, upright, from the south
    q = np.array(q, float); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); turn = n[:, 2] < 0; q[turn] = q[turn][:, ::-1]; n[turn] *= -1
    n /= np.linalg.norm(n, axis=1)[:, None]; v = np.zeros(q.shape[:2], V); v["p"][..., :2] = np.round((q[..., :2] - org) * 100); v["p"][..., 2] = np.round((q[..., 2] + 20) * 250); v["p"][..., 3] = like
    v["n"] = np.round((n[:, None, :2] if normal is None else np.array(normal)) * 127); v["k"] = kind; return v


def level(q):  # 1: level, 0: upright
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return abs(n[:, 2]) / np.maximum(np.linalg.norm(n, axis=1), 1e-9)


def flat(ring, height):  # a polygon with a height for each of its corners -> triangles
    g = Polygon(ring); assert g.is_valid, shapely.is_valid_reason(g); at = {tuple(np.round(p, 6)): z for p, z in zip(ring, height)}
    return [[(*c, at[tuple(np.round(c, 6))]) for c in list(t.exterior.coords)[:3]] for t in shapely.constrained_delaunay_triangles(g).geoms]


# ---- the wall and the ground before it: tile 33009
j, T, org = load(33009); Q = xyz(T, org); mid = Q.mean(1); kind = T["k"][:, 0]
u, w = Q[:, 1, :2] - Q[:, 0, :2], Q[:, 2, :2] - Q[:, 0, :2]; area = abs(u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]) / 2
line = lambda x: np.interp(x, [957.9, 958.7, 984.6], [-168.21, -168.4, -174.56])
xs = np.array([957.9, 961.7, 965.4, 970.0, 974.4, 978.5, 981.5, 983.0]); TOP = np.interp(xs, [957.9, 966, 968.7, 974, 978.4, 980.5, 983.7, 984.6], [62.2, 61.9, 61.6, 60.95, 60.4, 60.2, 59.9, 59.6])
kerb = np.array([(965.4, -171.42), (970.9, -172.33), (976.72, -173.33), (976.75, -174.3), (979.9, -174.32), (982.5, -174.33), (983.0, -174.34)])  # back of the lane's kerb stones
stone = Q[(kind == STONE)].reshape(-1, 3); kz = np.array([stone[np.hypot(*(stone[:, :2] - c).T) < 0.45][:, 2].max(initial=-99) for c in kerb[:-1]]); kz = np.r_[kz, kz[-1] + 0.48]; assert (np.diff(kz) > 0).all() and kz[0] > 54 and kz[-1] < 58.5, kz  # the last one lies between two stones
south = np.array([(957.9, -172.56, 53.62), (958.22, -172.61, 53.67), (960, -172.99, 53.8), (963, -173.64, 54.01), (964.69, -174.0, 54.22), (966.0, -174.28, 54.38), (966.4, -174.37, 54.42)])  # edge of Sao Vicente's own paving
def lane(x, y):  # height of the lane, which stays as it is
    for i in np.flatnonzero((kind == ASPHALT) & (area > 0.03) & (abs(mid[:, 0] - x) < 9) & (abs(mid[:, 1] - y) < 9)):
        s = np.linalg.solve(np.vstack([Q[i][:, :2].T, np.ones(3)]), [x, y, 1])
        if s.min() > -1e-3: return float(s @ Q[i][:, 2])
    raise ValueError((x, y))
foot = np.column_stack([xs, line(xs) - 0.15, np.interp(xs, [957.9, 962, 965.4, 970.9, 976.7, 982.5, 983.0], [53.95, 54.4, kz[0], kz[1], kz[2] + 0.05, kz[5] + 0.05, kz[6] + 0.05])])
top = np.column_stack([xs, line(xs), TOP])
back = np.array([(957.9, -166.55), (961.6, -166.95), (964.85, -167.42), (965.4, -167.62), (966.3, -169.4), (966.5, -169.65), (968.7, -169.93), (973.7, -170.58), (974.45, -170.75), (974.4, -171.52), (978.4, -171.62), (978.5, -172.62), (980.5, -173.1), (981.5, -173.32), (983.0, -173.8)])
bz = np.where(back[:, 0] < 961.65, 62.25, np.interp(back[:, 0], xs, TOP) + 0.05)
back[8:11] += [(0.1, 0.1), (0.1, 0.1), (0.1, 0.1)]; bz[8:11] = 61.17, 61.17, 60.68  # there the upper street has only a kerb, without a face on our side
edge = [(x, y, lane(x, y)) for x, y in ((966.4, -174.02), (966.0, -173.0), (965.7, -172.2))]
paved = np.vstack([south, edge, [(965.4, -171.5, kz[0])], foot[:3][::-1]]); verge = np.vstack([np.column_stack([kerb - (0, 0.08), kz - 0.02]), foot[2:][::-1]]); ledge = np.vstack([top, np.column_stack([back, bz])[::-1]])
WHOLE = Polygon(np.vstack([south[:, :2], [e[:2] for e in edge], kerb - (0, 0.08), back[::-1]])); assert WHOLE.is_valid, shapely.is_valid_reason(WHOLE)
KERB = shapely.union(WHOLE, shapely.LineString(kerb).buffer(0.35, cap_style="flat"))  # the old slope is steep: a hand's breadth of it left beside the kerb would stand up like a low wall
wall = []
for a, b, c, d in zip(foot, foot[1:], top, top[1:]): wall += [(a, b, d), (a, d, c)]
assert (top[:, 2] > foot[:, 2] + 1).all()
new = [made(flat(paved[:, :2], paved[:, 2]), PAVEMENT, org, 32764), made(flat(verge[:, :2], verge[:, 2]), GREEN, org, 32764), made(flat(ledge[:, :2], ledge[:, 2]), GREEN, org, 32764), made(wall, BLOCK, org, 32764, (-0.23, -0.965))]
parts, first = [], None
for i in range(len(T)):
    if area[i] < 0.03 or kind[i] == STONE:  # kerbs and walls: whole or not at all; the parapet on top (over 60.5 m, or its foot) stays
        gone = WHOLE.buffer(-0.03).contains(shapely.Point(mid[i, :2])) and mid[i, 0] < 965.3 and Q[i][:, 2].max() < 58
        parts.append(T[i : i + (not gone)]); continue
    g, hole = Polygon(Q[i][:, :2]), KERB if kind[i] == BLOCK else WHOLE
    if not g.intersects(hole) or g.intersection(hole).area < 1e-3:
        parts.append(T[i : i + 1])
        continue
    if first is None and kind[i] == BLOCK and i < j["far"]: first = i
    inv = np.linalg.inv(np.vstack([Q[i][:, :2].T, np.ones(3)])); out = []
    for q in shapely.get_parts(g.difference(hole)):
        if q.geom_type != "Polygon" or q.area < 2e-3: continue
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            c = np.array(t.exterior.coords)[:3]; s = (inv @ np.column_stack([c, np.ones(3)]).T).T; v = made([np.column_stack([c, s @ Q[i][:, 2]])], kind[i], org, T["p"][i, 0, 3])[0]
            c = xyz(v, org)[:, :2]; s = (inv @ np.column_stack([c, np.ones(3)]).T).T; v["n"] = np.clip(np.round(s @ T["n"][i].astype(float)), -127, 127); v["d"] = T["d"][i, 0]; out.append(v)
    parts.append(np.array(out) if out else T[:0])
parts[first] = np.concatenate([parts[first], *new])
WEST = Polygon([(928, -213), (955, -213), (955, -222), (947.3, -255), (963, -258), (963, -282), (928, -282)])  # behind the houses, up to the monastery's west end
OUT = Polygon(json.loads(pathlib.Path("parts/sao_vicente/place.json").read_text())["outline"])
for q in parts:  # the sand-coloured strip along the palace: pavement
    for t in q:
        c = xyz(t, org).mean(0)
        if t["k"][0] == PATH and 924 < c[0] < 959 and -174 < c[1] < -166: t["k"] = PAVEMENT
        elif t["k"][0] == BLOCK and WEST.contains(shapely.Point(c[:2])) and level(xyz(t, org)[None])[0] > 0.68: t["k"] = GREEN
save(33009, j, [q.copy() for q in parts])

# ---- the garden: level bare ground round the pond becomes grass
GARDEN = Polygon([(953, -255), (1063, -277.5), (1062, -300), (1024, -300), (984, -290), (975.5, -279), (955.5, -275), (951, -262)])


def pond():  # stone rim, water 40 to 50 cm under its top. Stone carries nobody, so one walks round the pond and not over it
    c = np.array([(974.12, -263.75, 52.9), (971.81, -275.12, 52.88), (1033.38, -287.75, 52.88), (1035.75, -276.31, 53.13)])  # turning left; lies whole in tile 33008, whose box reaches 60 m further
    ring = lambda d: np.array(Polygon(c[:, :2]).buffer(d, join_style="mitre").exterior.coords)[:-1]
    at = lambda q: q[[int(np.argmin(np.hypot(*(q - p).T))) for p in c[:, :2]]]
    z, low = c[:, 2:], np.full((4, 1), 52.70)
    rows = [np.hstack(q) for q in ((at(ring(0.03)), z - 0.05), (c[:, :2], z + 0.26), (at(ring(-0.45)), z + 0.26), (at(ring(-0.48)), low - 0.05))]  # foot, outer edge, inner edge, under water; both faces lean a little, so that they look the right way
    stone = [t for a, b in zip(rows, rows[1:]) for k in range(4) for t in ((a[k], a[(k + 1) % 4], b[(k + 1) % 4]), (a[k], b[(k + 1) % 4], b[k]))]
    w = np.hstack([at(ring(-0.46)), low])
    return np.concatenate([made(stone, STONE, org, 32764), made([w[[0, 1, 2]], w[[0, 2, 3]]], POOL, org, 32764)])


for i in (33008, 34008):
    j, T, org = load(i); T = T.copy(); c = xyz(T, org).mean(1); near = shapely.contains_xy(shapely.union_all([GARDEN, WEST, shapely.box(975, -330, 1040, -298)]), c[:, 0], c[:, 1]) & (T["k"][:, 0] == BLOCK) & (level(xyz(T, org)) > 0.68)
    T["k"][near] = GREEN; print("grass", int(near.sum())); parts = [T[a : a + 1] for a in range(len(T))]
    water = np.flatnonzero((T["k"][:, 0] == POOL) & Polygon([(970, -262), (1037, -274), (1037, -289), (970, -277)]).contains(shapely.points(c[:, :2]))); assert len(water) == 2
    for a in water: parts[a] = T[:0]
    if i == 33008: parts[water[0]] = pond()
    save(i, j, parts)
