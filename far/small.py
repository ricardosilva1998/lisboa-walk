# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A small city of its own round one place that lies far from the rest: a circle, built by the same scripts in a folder of its own, far/cache/small/<name>/ (parts of the repo are links, the scripts copies).
python3 far/small.py luz|alvalade      then: python3 tools/slot.py sh far/small.sh luz|alvalade
The circle is far/cache/small/<name>/far/data/area.json, which ground.py reads instead of its own list."""

import json, math, pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
# the rest of Lisbon, piece by piece (docs/rest-of-lisbon.md), in the order of building, as in parts/roads_plan/plan.py: convex, turning left; a side lies on ground that stands before, all of it, or on none
PIECES = {
    "saldanha": [(-1110.1, 2371.5), (541.1, 1831.8), (1162.5, 3732.8), (-488.7, 4272.5)],
    "campo_grande": [(-488.7, 4272.5), (1162.5, 3732.8), (1500, 5480), (-600, 6130)],
    "benfica": [(-488.7, 4272.5), (-555.5, 5387.0), (-1950, 5880), (-2870, 5880), (-2870, 5050.9)],
    "arroios": [(317.0, 1146.1), (1555.4, 741.3), (2400.8, 3328.0), (1162.5, 3732.8)],
    "sete_rios": [(-2767.7, 2154.3), (-1334.2, 1685.8), (-488.7, 4272.5), (-1922.2, 4741.0)],
    "roma": [(1162.5, 3732.8), (2400.8, 3328.0), (2949.4, 5006.2), (1500.0, 5479.9)],
    "beato": [(1400.2, 266.7), (2473.7, -84.2), (3727.0, 780.7), (3851.3, 1160.9), (1900.9, 1798.4)],
    "marvila": [(1900.9, 1798.4), (3851.3, 1160.9), (4921.5, 2504.1), (2400.8, 3328.0)],
    "olivais": [(2400.8, 3328.0), (3780.9, 2876.9), (4329.4, 4555.1), (2949.4, 5006.2)],
    "oriente": [(3780.9, 2876.9), (4921.5, 2504.1), (5783.7, 4079.8), (4329.4, 4555.1)],
    "olivais_norte": [(2949.4, 5006.2), (4329.4, 4555.1), (4927.5, 6385.1), (3547.5, 6836.2)],
    "nacoes": [(4329.4, 4555.1), (5783.7, 4079.8), (6476.9, 5878.7), (4927.5, 6385.1)],
    "trancao": [(5355.3, 6245.3), (6476.9, 5878.7), (7056.0, 7425.3), (5867.9, 7813.6)],
}
INSIDE = {"campo_grande": ["alvalade"], "benfica": ["luz"]}  # places built in detail that stand in a piece
ROADS = {"benfica": "luz", "saldanha": "next/saldanha"}  # the road team's file where its name differs; next/: the tunnel of Avenida Joao XXI goes on into Arroios
SMALL = {"luz": (-2401.3, 5325.9, 400), "alvalade": (-134.0, 5580.9, 400)}  # x, y, metres; agreed with "stadiums"


def link(at, to):
    at.parent.mkdir(parents=True, exist_ok=True)
    if not at.is_symlink():
        at.symlink_to(to)


def edge(a, b, far=HERE):  # the big city's own ground, or that of the piece built in the folder far, along the line a, b: x, y and the height under its pavements, a point at every corner of its triangles
    import gzip, struct
    import numpy as np

    index = json.loads((far / "cache/uncut/index.json").read_text())
    a, b = np.array(a), np.array(b)
    u = (b - a) / np.hypot(*(b - a))
    low = {"asphalt", "sett", "tram", "rail", "ballast", "tram_up"}
    out = []
    for t in index["tiles"]:
        raw = gzip.decompress((far / f"cache/uncut/{t[0]}.tile").read_bytes())
        h = struct.unpack_from("<I", raw)[0]
        head = json.loads(raw[4 : 4 + h])
        n, m, o = head["n"], head["m"], 4 + h
        v = np.frombuffer(raw, "<u2", 4 * n, o).reshape(-1, 4)[:, :3] * (0.01, 0.01, 0.004) + (t[1] - 128, t[2] - 128, -20)
        k = np.frombuffer(raw, "u1", n, o + 10 * n)
        d = v[:, :2] - a
        s, off = d @ u, d[:, 0] * -u[1] + d[:, 1] * u[0]
        on = (np.abs(off) < 0.12) & (s > -0.05) & (s < np.hypot(*(b - a)) + 0.05) & (np.array(index["kinds"])[k] != "stone")
        out += [(s[i], *v[i, :2], v[i, 2] - (0 if index["kinds"][k[i]] in low else 0.02 if index["kinds"][k[i]] == "pool" else 0.12)) for i in np.flatnonzero(on)]
    out = np.array(sorted(out))
    S, Z = out[:, 0], out[:, 3]
    deck = np.array([Z[(S < s - 0.05) & (S > s - 15)].min(initial=1e9) < z - 3 and Z[(S > s + 0.05) & (S < s + 15)].min(initial=1e9) < z - 3 for s, z in zip(S, Z)])
    for g in np.split(np.flatnonzero(deck), np.flatnonzero(np.diff(np.flatnonzero(deck)) > 1) + 1) if deck.any() else []:  # the top of a bank is no bridge: a deck ends with a drop, on one side at least
        i, j = max(g[0] - 1, 0), min(g[-1] + 1, len(S) - 1)
        deck[g] = max((Z[g[0]] - Z[i]) / (S[g[0]] - S[i] + 0.1), (Z[g[-1]] - Z[j]) / (S[j] - S[g[-1]] + 0.1)) > 1
    if deck.any():  # lower ground close by on both sides: a bridge across the edge, no part of the ground
        print("edge: bridges left out at", sorted({round(float(s)) for s in S[deck]}))
        out = out[~deck]
    s, p, z = [], [], []
    for g in np.split(out, np.flatnonzero(np.diff(out[:, 0]) > 0.02) + 1):
        zs = np.sort(g[:, 3])
        if np.ptp(zs) > 0.05:
            print(f"edge at {g[0, 0]:.1f} m: heights from {zs[0]:.2f} to {zs[-1]:.2f}, the", "lower one counts" if far == HERE else "upper one counts")  # a bridge, or in a piece a road tunnel
            zs = zs[zs < zs[0] + 0.05] if far == HERE else zs[zs > zs[-1] - 0.05]
        s.append(g[:, 0].mean()), p.append(g[:, 1:3].mean(0)), z.append(zs.mean())  # they stand up to 5 cm beside the straight line
    print(f"edge: {len(s)} points, {z[0]:.1f} to {z[-1]:.1f} m, the longest gap {np.diff(s).max():.1f} m")
    return [[*q.round(3).tolist(), round(float(h), 3)] for q, h in zip(p, z)]


def folder(name):
    root = HERE / "cache/small" / name
    far = root / "far"
    for d in ("data", "cache/checks", "tiles", "shots"):
        (far / d).mkdir(parents=True, exist_ok=True)
    for f in [*HERE.glob("*.py"), HERE / "tiles.js", HERE / "make.sh", HERE / "ways.mjs"]:
        shutil.copy2(f, far)
    if (HERE / "cache/look/piece-tiles.js").exists():  # its colours (look/piece.py) are read by houses.py and sheet.py
        shutil.copy2(HERE / "cache/look/piece-tiles.js", far / "tiles.js")
    for d in ("tools", "city", "reference", "layout.json"):
        link(root / d, ROOT / d)
    link(far / "data/trees.glb", HERE / "data/trees.glb")
    link(far / "cache/around.npz", HERE / "cache/around.npz")
    (root / "app").mkdir(exist_ok=True)
    return root, far


def grounds(name):  # what stands before this piece: folder and area
    from shapely import Polygon

    order = list(PIECES)
    return [(HERE, Polygon([q[:2] for q in json.loads((HERE / "data/index.json").read_text())["area"]])), *((HERE / "cache/small" / n / "far", Polygon(PIECES[n])) for n in order[: order.index(name)])]


def seams(name):  # for each side of a piece the grounds it lies on
    from shapely import LineString

    p, out = PIECES[name], []
    for a, b in zip(p, p[1:] + p[:1]):
        side = LineString([a, b])
        out.append([far for far, area in grounds(name) if side.intersection(area.buffer(0.15)).length > 2])
    return out


def corners(name, on):  # on: for each side the points the neighbours have there. And a corner where a later piece begins
    p, out = PIECES[name], []
    for k, (a, b) in enumerate(zip(p, p[1:] + p[:1])):
        between = on[k] or sorted((q for n, v in PIECES.items() if n != name for q in v if min(math.dist(q, a), math.dist(q, b)) > 0.3 and abs(math.dist(q, a) + math.dist(q, b) - math.dist(a, b)) < 0.01), key=lambda q: math.dist(q, a))
        out += [a, *between]
    return out


def piece(name):
    from map import back
    import fetch

    p = PIECES[name]
    root, far = folder(name)
    sides = list(zip(p, p[1:] + p[:1]))
    lines = []
    for (a, b), before in zip(sides, seams(name)):
        q = sorted((q for far_ in before for q in edge(a, b, far_)), key=lambda q: math.dist(q[:2], a))
        lines.append([v for n, v in enumerate(q) if not n or math.dist(v[:2], q[n - 1][:2]) > 0.02])
    on = [[q[:2] for q in line if min(math.dist(q[:2], a), math.dist(q[:2], b)) > 0.3] for line, (a, b) in zip(lines, sides)]  # the outline has a corner wherever the neighbour has one
    (far / "data/area.json").write_text(json.dumps({"polygon": corners(name, on)}))
    first = next(k for k in range(len(p)) if lines[k] and not lines[k - 1])  # the joined sides follow each other
    joined = [k % len(p) for k in range(first, first + len(p)) if lines[k % len(p)]]
    assert [k % len(p) for k in range(first, first + len(joined))] == joined, "the joined sides are not in one row"
    line = []
    for k in joined:
        line += lines[k][1:] if line and math.dist(line[-1][:2], lines[k][0][:2]) < 0.3 else lines[k]
    from shapely import LineString, Polygon, get_coordinates, unary_union

    row = [p[joined[0]], *(sides[k][1] for k in joined)]
    back_ = get_coordinates(LineString(row).offset_curve(-60, join_style="mitre")).round(3).tolist()[::-1]  # 60 m into the ground that stands: there it is a place of its own
    assert math.dist(back_[0], row[-1]) < 61 > math.dist(back_[-1], row[0])
    here = root / "parts/edge"
    here.mkdir(parents=True, exist_ok=True)
    (here / "seam.json").write_text(json.dumps(line + [[*q, 0] for q in back_]))
    (here / "place.json").write_text(json.dumps({"name": "the big city", "outline": [*map(list, row), *back_]}))
    if (plan := HERE.parent / f"parts/roads_plan/{ROADS.get(name, name)}.json").exists():
        (here / "roads.json").write_bytes(plan.read_bytes())
        (here / "tubes.py").write_bytes((HERE.parent / "parts/roads_plan/tubes.py").read_bytes())
    ground_ = unary_union([area for _, area in grounds(name)]).buffer(0.5).buffer(-0.5)  # all that has its own ground already
    (here / "city.json").write_text(json.dumps([list(q) for q in ground_.exterior.coords[:-1]]))
    own_ = INSIDE.get(name, [])
    [place(root, n) for n in own_]
    (root / "app/places.json").write_text(json.dumps(["edge", *own_]))
    hide = {k: type(v)() for k, v in json.loads((HERE / "data/hide.json").read_text()).items()} | {"note": f"the piece {name}, written by small.py", "seams": ["edge", *own_], "stands": {n: {"place": n} for n in own_}, "fitted_to_next": ["the big city", *(json.loads((ROOT / f"parts/{n}/place.json").read_text())["name"] for n in own_)]}
    del hide["hold_to"]
    (far / "data/hide.json").write_text(json.dumps(hide))
    q = [back(x, y) for x, y in p]
    lat, lon = zip(*q)
    fetch.OUT = far / "cache"
    m = 0.0012  # 100 m
    fetch.osm("osm", min(lat) - m, max(lat) + m, min(lon) - m, max(lon) + m, 2, 2)
    f = far / "cache/osm-crossings.json"  # fetch.py asks for lines and areas only
    if not f.exists():
        import urllib.parse

        box = f"{min(lat) - m:.5f},{min(lon) - m:.5f},{max(lat) + m:.5f},{max(lon) + m:.5f}"
        f.write_bytes(fetch.get("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": f"[out:json][timeout:100][bbox:{box}];node[highway=crossing];out body;"}).encode()))
    for f in (far / "cache").glob("osm-[0-9]*.json"):  # a crossing comes twice, the second time without its tags
        d = json.loads(f.read_text())
        every = {}
        for e in d["elements"]:
            if (k := (e["type"], e["id"])) not in every or "tags" in e:
                every[k] = e
        if len(every) < len(d["elements"]):
            f.write_text(json.dumps({"elements": list(every.values())}))
    fetch.city("", min(lat), max(lat), min(lon), max(lon))


def place(root, name):  # outline as it is now, and the heights along it as a seam
    p = json.loads((ROOT / f"parts/{name}/place.json").read_text())
    here = root / "parts" / name
    here.mkdir(parents=True, exist_ok=True)
    (here / "place.json").write_text(json.dumps(p))
    ring = [[*q, z] for q, z in zip(p["outline"], p["height"], strict=True)]
    seam = []
    for a, b in zip(ring, ring[1:] + ring[:1]):  # a point a metre, or the ground sags between them
        n = max(1, round(math.dist(a[:2], b[:2])))
        seam += [[round(a[i] + (b[i] - a[i]) * k / n, 3) for i in range(3)] for k in range(n)]
    (here / "seam.json").write_text(json.dumps(seam + seam[:1]))
    return p


def prepare(name):
    from fetch import city, osm
    from map import back
    import fetch

    x, y, r = SMALL[name]
    root, far = folder(name)
    (far / "data/area.json").write_text(json.dumps({"circle": [x, y, r]}))
    p = place(root, name)
    (root / "app/places.json").write_text(json.dumps([name]))
    empty = json.loads((HERE / "data/hide.json").read_text())
    hide = {k: type(v)() for k, v in empty.items()} | {"note": f"the small city round {name}, written by small.py", "seams": [name], "stands": {name: {"place": name}}, "fitted_to_next": [p["name"]]}
    del hide["hold_to"]
    corner = HERE / f"data/corner-{name}.json"  # one corner set by hand (corner.py)
    if corner.exists():
        c = json.loads(corner.read_text())
        (root / "parts" / name / "walls.json").write_text(json.dumps(c["edges"]))
        hide |= {"calm": c["calm"], "edges": [f"{name}/walls.json"]}
    (far / "data/hide.json").write_text(json.dumps(hide))
    # the map: what "stadiums" has fetched already (460 m to each side), and the city's open layers (CC0)
    every = {}
    for e in json.loads((ROOT / f"parts/{name}/cache/osm-raw.json").read_text())["elements"]:  # a crossing comes twice, the second time without its tags
        k = (e["type"], e["id"])
        if k not in every or "tags" in e:
            every[k] = e
    (far / "cache/osm-00.json").unlink(missing_ok=True)  # it was a link once
    (far / "cache/osm-00.json").write_text(json.dumps({"elements": list(every.values())}))
    q = [back(x + a * (r + 60), y + b * (r + 60)) for a in (-1, 1) for b in (-1, 1)]
    lat, lon = zip(*q)
    fetch.OUT = far / "cache"
    city("", min(lat), max(lat), min(lon), max(lon))


if __name__ == "__main__":
    sys.path[:0] = [str(HERE), str(ROOT / "city")]
    for name in sys.argv[1:]:
        (piece if name in PIECES else prepare)(name)
