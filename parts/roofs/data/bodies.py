# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roofs of large buildings and of plain houses that no front of rows.js stands on: uv run -q --with numpy --with shapely --with rasterio --with pyproj python parts/roofs/data/bodies.py [place ...]      -> <place>_bodies.json, one list per place
A body is one simple roof: its ring and one letter per side by hand (from cache/big/map.png), eave, slope and flat top from the laser. Wings overlap at their corners: the higher skin wins, so valleys come by themselves."""
import importlib.util, json, pathlib, random, subprocess, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
here = pathlib.Path(__file__).resolve().parent; root = here.parents[2]; sys.path[:0] = [str(root / "tools"), str(root / "far"), str(root / "parts/roofs")]
import osm
from height import height
from make import grid
A = {k: g for k, (t, g) in osm.load()[5].items() if g is not None and ("building" in t or "building:part" in t)}
read = lambda p: json.loads((root / "parts" / p).read_text()); orient = shapely.geometry.polygon.orient
RED, OLD, ORANGE = ["a8604a", "9d5a48", "b06a50"], ["8f5040", "9a5c4a", "85493b"], ["b4683f", "ad6242", "b8714a"]; SLATE, ZINC = "565a60", "8d9292"
JOBS = {}      # place -> [(id, ring, sides or None, options)]


def body(place, id, ring, sides=None, **o):  # ring: polygon or points; sides None: all eaves, "p" where another house of the map touches
    p = ring if isinstance(ring, Polygon) else Polygon(ring); r = orient(Polygon(p.exterior).simplify(o.pop("simple", .3))); JOBS.setdefault(place, []).append([id, r, sides, o])


def bar(a, b, w):  # rectangle w metres wide round the ridge line a to b, sides in the order: start, right, end, left
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); n = np.array([-u[1], u[0]]) * w / 2; return Polygon([a + n, a - n, b - n, b + n])


def steps(poly, lines):  # a long building cut across: the pieces from the first line on, the cut sides as gables
    out = []; rest = poly
    for a, b in lines:
        a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); n = np.array([-u[1], u[0]]); half = Polygon([a - u * 99, b + u * 99, b + u * 99 + n * 99, a - u * 99 + n * 99]); out.append(max(shapely.get_parts(rest.intersection(half)), key=lambda g: g.area)); rest = max(shapely.get_parts(rest.difference(half)), key=lambda g: g.area)
    return [*out, rest]


def frame(o, u):  # rectangles in a building's own direction, metres from corner o: sides 0 low v, 1 high u, 2 high v, 3 low u (tables: cache/big/local.py)
    o, u = np.array(o, float), np.array(u, float) / np.hypot(*u); v = np.array([-u[1], u[0]]); return lambda x0, y0, x1, y1: Polygon([o + u * x + v * y for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])


def letters(ring, whole, gable=None):  # e on the building's outline, g on a cut or where the side runs across the given ridge direction
    P = list(ring.exterior.coords); out = ""
    for p, q in zip(P, P[1:]):
        d = np.array(q) - p; L = np.hypot(*d); mid = Point((np.array(p) + q) / 2); across = gable is not None and abs(d @ np.array(gable)) / L / np.hypot(*gable) < .4; out += "e" if whole.exterior.distance(mid) < .7 and not across else "g"
    return out


def orders():
    # Casa do Alentejo and the stage house of the Coliseu
    house = Polygon(read("santo_antao/place.json")["outline"])      # nothing may stick out of it: the hill's own ground lies behind the east edge at z 21 to 22
    for n, a, b, w in (("middle", (22.5, 231.4), (42, 238.2), 8), ("north", (12.5, 251.8), (46, 262), 7), ("south", (41, 226.5), (57, 233), 8)): body("santo_antao", "alentejo_" + n, bar(a, b, w).intersection(house).difference(Polygon([(26.2, 215.5), (13.8, 253.4), (0, 250), (12, 210)])), tones=OLD, chimney=[])
    # heights from the zone, surface of the tiles = z + .3. East: one slope down to the west. West: only the back slope, the front one belongs to sao-domingos
    r = np.array([(26.2, 215.5), (13.8, 253.4)]); u = (r[1] - r[0]) / np.hypot(*(r[1] - r[0])); back = r + 5 * np.array([u[1], -u[0]])
    for n, q, z, k in (("east_s", [(55.1, 228.9), (60.5, 231.5), (51.5, 249.8), (46.1, 247.2)], 18.0, .4), ("east_n", [(47., 247.6), (51.5, 249.8), (44.8, 263.6), (40.3, 261.4)], 17.3, .62), ("west", [back[0], back[1], r[1], r[0]], 17.85, .45)): body("santo_antao", "alentejo_" + n, q, "egpg" if n == "west" else "gpge", z=z, pitch=k, tones=OLD, chimney=[], simple=.01)
    S = [(31., 311.), (56., 317.), (62., 292.5), (59.8, 281.1), (47.5, 276.6), (43., 283.)]; body("santo_antao", "coliseu_stage", S, "eeeeee", z=30., pitch=.45, tones=OLD, chimney=[]); body("santo_antao", "coliseu_west", [(28.6, 307.8), (41, 274), (47.5, 276.6), (43, 283), (33.5, 309.5)], tones=OLD, chimney=[], sides_=((28.6, 307.8), "e"))
    for k in ("w1561006349", "w1561006350"): r = orient(Polygon(A[k].exterior).simplify(2)); body("santo_antao", k, r, letters(r, r, (-.36, .93)), tones=OLD, chimney=[], simple=.01)      # front building of the Coliseu: two long halves with a valley between them
    # Bairro Alto, houses inside the blocks: the zone's own choice and heights (its backs.py, writes nothing here). Our tiles lie over its plain roof, which can stay
    spec = importlib.util.spec_from_file_location("backs", root / "parts/bairro_alto/backs.py"); backs = importlib.util.module_from_spec(spec); spec.loader.exec_module(backs); got = []
    def stop(*_): raise StopIteration
    backs.body = lambda P, lo, eave, *_: got.append((P, eave)); backs.passage = stop
    try: backs.main()
    except StopIteration: pass
    for i, (P, eave) in enumerate(got): body("bairro_alto", f"back_{i}", P if P.geom_type == "Polygon" else max(P.geoms, key=lambda g: g.area), z=round(eave, 2), tones=OLD)
    # Sao Carlos: the opera and the three steps of Sao Luiz
    g = A["w96321688"]; r = orient(Polygon(g.exterior).simplify(1.2)); body("sao_carlos", "opera", r, simple=1.2, z=39.3, tones=OLD, chimney=[], sides_="south")
    g = orient(Polygon(A["w146784835"].exterior).simplify(.8)); low, mid, high = (q.simplify(.5) for q in steps(g, [((-397, -385.5), (-383, -391.5)), ((-416, -413), (-393.5, -421))])[:3]); 
    for n, q in (("low", low), ("mid", mid), ("high", high)): body("sao_carlos", "luiz_" + n, q, letters(orient(q), g, (-.437, -.899)), tones=RED, chimney=[], simple=.01, wall_down=6, **({"pitch": .68} if n == "low" else {}))
    # low roofs under the terrace of Santa Catarina
    for k in ("w476387977", "w272456333", "w290236164", "w290236155", "w1378976026"):
        if k in A: body("santa_catarina", k, A[k], tones=OLD)
        else: print("santa_catarina", k, "is not on the map")
    # Palacio Faria: cap of the lookout tower
    T = next(q for q in read("principe_real/data/bodies.json") if q["id"] == "tower"); body("principe_real", "faria_tower", T["p"], z=T["top"] - 2.2, pitch=1.05, metal=True, sheet=SLATE, chimney=[])
    # plain houses with outline, eaves and top measured by their own team
    for place in ("arte_antiga", "necessidades"):
        for h in read(place + "/data/bodies.json"):
            if not h["own"]: body(place, h["id"], h["ring"], z=h["eaves"], tones=OLD)
    for h in read("restelo/data/site.json")["houses"]:
        if 760790799 <= h["id"] <= 760790817 and h["id"] != 760790807: body("restelo", str(h["id"]), h["pts"], "saddle", tones=ORANGE, white=True, simple=.5)
        elif h["id"] == 138040296: body("restelo", str(h["id"]), h["pts"], None, tones=ORANGE, white=True)
    for k, h in read("sao_bento/data/footprints.json").items():      # its "roof" is the middle of the roof, not the eave: cache/big/compare.py
        if k not in ("475487282", "476162236"): body("sao_bento", k, h["xy"], tones=OLD, **({"z": 30.73} if k == "1566332177" else {}))      # those two are flat and the zone's; the third needs a full storey uphill
    for k, xy in read("estrela/data/calcada.json")["houses"].items(): body("estrela", k, xy, tones=OLD)
    # Sao Roque: eaves from the table in its STUDY.md b); Sao Vicente: outlines from its orders
    m = read("sao_roque/data/map.json"); m = {**m["ways"], **m["rels"]}
    for k, z in {"96527793": 64.7, "242662953": 65., "242662974": 66.1, "242662984": 65.4, "242662971": 63.3, "96494637": 67.2, "r1390102": 68.1, "96494542": 69.2, "96494533": 69.4, "96494622": 70.6, "96494510": 69.7, "96494616": 65.3, "96301711": 64.1}.items(): body("sao_roque", k, m[k]["p"], z=z, tones=RED)
    body("sao_vicente", "wing_se", [(949, -252.3), (1060.4, -274.9), (1074.9, -203.3), (1061.2, -200.5), (1049.4, -258.4), (951.7, -238.5)], "eeeeee", z=74.1, pitch=.49, tones=OLD, chimney=[]); body("sao_vicente", "wing_w", [(958.2, -243.8), (967.6, -245.8), (974.1, -213.8), (964.7, -211.9)], "eeee", z=74.4, pitch=.48, tones=OLD, chimney=[])
    # convent of Estrela, r3241455: wings round three courtyards, orange tiles, no dormers in photos 6 and 282
    f = frame((-1857.8, 491.2), (.859, -.512)); q = dict(tones=ORANGE, chimney=[], pitch=.45)
    for n, r, z in (("west", (-.9, 0, 20.5, 88.5), 75.3), ("north", (0, 70.2, 59, 88), 75.6), ("east", (36.4, 40, 59, 87.7), 75.3), ("cross", (12, 33.5, 59, 55), 75.5), ("south", (0, 0, 47, 18.5), 75.8), ("inner_w", (36.3, 8, 47.5, 42), 75.0), ("inner_e", (47.5, 4, 58.2, 40), 76.4), ("front", (42, -1.7, 84, 8.3), 76.3), ("se", (72.8, -1.7, 83.9, 24.5), 76.3), ("low", (55, 18.7, 80, 24.6), 76.0), ("tower_nw", (-8, 75.2, 7, 88.9), 78.6), ("tower_sw", (-9.7, -.7, -.9, 13.8), 83.4)): body("estrela", "convent_" + n, f(*r), "eeee", z=z, **q)
    # palace of Necessidades, r12988834: high north wing round a small court, two long front wings, low older wings. shortcut: the tall round pink chimneys (photo 123) are not in the kit, plain ones stand there
    f = frame((-2822, 37.6), (-.44, .898)); N = "necessidades"; q = dict(tones=RED, chimney=[])
    body(N, "palace_north", f(95.3, -127, 118.6, -57), "eeee", z=46., pitch=.57, tones=RED, dorm=[dict(side=1, at=t, kind="hip", w=1.6, h=1.5) for t in (17, 35, 53)], chimney=[])
    for n, r, z, k in (("court_w", (74.5, -127, 90.4, -88), 46.6, .57), ("court_s", (74.5, -104, 107, -87.6), 46.6, .57), ("court_n", (74.5, -126.9, 107, -113.6), 46., .57), ("front_w", (8.8, -90, 73, -73.7), 38.6, .43), ("front_e", (18, -130.6, 62, -117.6), 39., .5), ("corner_w", (8.7, -102.6, 20, -88), 38.8, .5), ("corner_e", (10.3, -134.6, 21, -107.6), 38.8, .5), ("old_front", (9, -41.5, 106, -28), 31.7, .5), ("old_side", (28.6, -34, 46.5, 4), 30.3, .42), ("old_mid", (69.5, -34, 84.5, 4), 30.4, .48), ("old_back", (28.6, -5.8, 87, 10), 30.6, .43), ("old_link", (88, -30, 97.5, 12), 29., .42), ("old_end", (103, -40, 112.3, 5), 29., .3)): body(N, "palace_" + n, f(*r), "eeee", z=z, pitch=k, **q)
    for k in ("r12988833", "r12988912", "r12988939"): body(N, k, A[k], "all", tones=OLD, simple=1.2, chimney=[])
    # palace of Belem and its riding school: corners, eaves and ridges are the zone's own (parts/belem_palace/marks.py, palace() and riding(), 23 December); pitch so that our ridge ends at theirs
    B = "belem_palace"; deep = lambda a, b, d: [a, b, *(tuple(np.array(p) + d * np.array([a[1] - b[1], b[0] - a[0]]) / np.hypot(b[0] - a[0], b[1] - a[1])) for p in (b, a))]
    for n, q, eave, ridge, tones in (("west", deep((-5629.9, -17.5), (-5621., -18.2), 20), 12., 16.4, OLD), ("west_low", deep((-5638., -15.2), (-5629.9, -15.85), 18), 10.4, 13.6, OLD), ("mid_w", deep((-5620.9, -15.2), (-5608.7, -16.2), 19), 12.9, 15.1, OLD), ("middle", deep((-5608.7, -13.7), (-5598.1, -14.6), 17), 15.2, 18.7, OLD), ("mid_e", deep((-5598.3, -17.2), (-5585.5, -18.2), 20), 12.4, 14.6, OLD), ("east", deep((-5585.7, -21.9), (-5576.6, -22.65), 23), 12.2, 16.4, OLD), ("east_low", deep((-5576.6, -20.9), (-5570.8, -21.4), 22), 10.8, 14.2, OLD),
        ("garden_w", [(-5635.3, 3.2), (-5616.6, 2.), (-5615.1, 37.1), (-5627.7, 46.2)], 12.6, 15.6, OLD), ("garden_n", [(-5628.2, 46.2), (-5615.1, 36.6), (-5598.1, 39.5), (-5602.2, 48.7)], 16.5, 21.1, OLD), ("garden_e", [(-5588.8, 1.8), (-5568.9, .2), (-5567.2, 16.4), (-5584.6, 17.7)], 9.8, 12.6, OLD), ("wing_1903", [(-5568.4, 6), (-5526.1, .4), (-5524.3, 14.2), (-5566.9, 18.2)], 12.6, 15.7, None),
        ("riding_front", [(-5561.9, -91.5), (-5518.9, -95.8), (-5517.7, -85.6), (-5560.7, -81.3)], 2.9, 4.9, ORANGE), ("riding_hall", [(-5528.3, -84.6), (-5522., -25.8), (-5542.9, -23.6), (-5549.5, -82.2)], 4.6, 9., ORANGE), ("riding_east", [(-5517.7, -85.6), (-5510.5, -22.9), (-5522., -21.6), (-5529.2, -84.4)], 3.3, 5.1, ORANGE)):
        r = orient(Polygon(q)); half = shapely.maximum_inscribed_circle(r).length; body(B, n, r, "eeee", z=eave, pitch=round((ridge - eave - .1) / (half + .5), 3), chimney=[], simple=.01, **(dict(tones=tones) if tones else dict(metal=True, sheet=SLATE)))
    # Palacio Faria: slate mansard of the front and the block behind; pediment and tower shaft are the zone's
    f = frame((-673, 417.6), (.9, .436)); q = dict(metal="all", sheet=SLATE, chimney=[]); body("principe_real", "faria_front", f(0, 0, 24, 8.6), "eeee", z=83.5, pitch=.2, mansard=[1.9, .6], **q); body("principe_real", "faria_back", f(6.6, 7, 24.2, 21.9), "eeee", z=82.6, pitch=.2, mansard=[1.9, .6], **q)
    # museum: west block with a steep middle and corner pavilions, the long palace; white palace
    M = "arte_antiga"; body(M, "museum_long", bar((-2150, -352.6), (-2051.5, -327.2), 14.5), "gege", tones=RED); body(M, "museum_block", bar((-2204.5, -373), (-2152.5, -361.2), 39), tones=RED, chimney=[])
    body(M, "museum_middle", bar((-2193, -370.2), (-2167, -364.3), 15), z=39.4, pitch=.62, tones=RED, chimney=[])
    for n, c in (("nw", (-2203, -357.5)), ("sw", (-2196.5, -388)), ("se", (-2157.5, -379.5))): c = np.array(c); u = np.array([.975, .221]) * 4; body(M, "museum_" + n, bar(c - u, c + u, 8), tones=RED, chimney=[], steep=True)
    for n, a, b, w, s in (("north", (-2345, -324.5), (-2305.5, -331.5), 9.5, None), ("west", (-2340.5, -321), (-2336, -357), 9, None), ("mid", (-2349, -357.5), (-2316, -365.8), 11, None), ("stub", (-2310, -326), (-2315, -341), 11, None), ("east", (-2316, -365.8), (-2295.5, -370.5), 10, None), ("south", (-2349, -368), (-2297, -381), 8, None), ("wing_e", (-2300.5, -367), (-2305, -389), 8.5, None), ("wing_w", (-2338, -365), (-2340.5, -378), 8, None)): body(M, "white_" + n, bar(a, b, w), s, tones=RED, chimney=[])


def main(only):
    orders(); jobs = [(p, *j, *grid(j[1])) for p, L in JOBS.items() if not only or p in only for j in L]; scan = height(np.concatenate([j[5] for j in jobs]), np.concatenate([j[6] for j in jobs]))[1]; at = 0; tree = shapely.STRtree(list(A.values())); keys = list(A); out = {}
    for place, id, ring, sides, o, X, Y in jobs:
        seen = scan[at:(at := at + len(X))]; R = [list(q) for q in ring.exterior.coords[:-1]]; n = len(R); E = [np.array(R[(i + 1) % n]) - R[i] for i in range(n)]; L = [np.hypot(*e) for e in E]; rnd = random.Random(id); long = E[int(np.argmax(L))] / max(L)
        if sides is None:
            near = [A[keys[k]] for k in tree.query(ring.buffer(1)) if A[keys[k]].intersection(ring).area < .3 * ring.area] if not any(c.isalpha() and c in "_" for c in id) else []; mates = [j[2] for j in jobs if j[0] == place and j[1] != id and "_" not in id and j[2].distance(ring) < 1 and j[2].intersection(ring).area < .3 * ring.area]
            touch = lambda i: sum(any(g.distance(Point(np.array(R[i]) + E[i] * t)) < .7 for g in near + mates) for t in (.1, .3, .5, .7, .9)) > 2; sides = "".join("p" if touch(i) else "e" for i in range(n))
            if "e" not in sides: sides = "".join("e" if i == int(np.argmax(L)) else c for i, c in enumerate(sides))
        elif sides == "all": sides = "e" * n
        elif sides == "saddle": run = E[int(np.argmin(np.abs([abs(e @ [0, 1]) / l - 0 for e, l in zip(E, L)])))]; run = run / np.hypot(*run); sides = "".join("e" if abs(e @ run) / l > .7 else "g" for e, l in zip(E, L))
        if o.get("sides_") == "south": sides = "e" * n; k = min(range(n), key=lambda i: R[i][1] + R[(i + 1) % n][1]); sides = sides[:k] + "g" + sides[k + 1:]
        elif o.get("sides_"): p = np.array(o["sides_"][0]); k = max(range(n), key=lambda i: L[i]); sides = "".join("e" if i == k else "p" for i in range(n))
        free = [LineString([R[i], R[(i + 1) % n]]) for i in range(n) if sides[i] == "e"]; D = np.where(shapely.contains(ring, shapely.points(X, Y)), np.min([shapely.distance(l, shapely.points(X, Y)) for l in free], axis=0), 0); ok = (D > 1.2) & np.isfinite(seen)
        if ok.sum() < 6: ok = D > 0
        if ok.sum() < 1: print(place, id, "too small for the laser"); continue
        d, h = D[ok], seen[ok]; z = o.get("z"); deep = float(D.max())
        if z is None: band = d < max(2.6, .35 * deep); k = np.median(h[band]) - np.median(d[band]) * .4; z = float(k) - .3; m = float(np.median(h)); z = m - .3 * deep - .3 if m - z > .62 * deep + 1 else z      # .3: our tiles lie that much over the wall top. If the eave comes out far too low there is a yard or shed along the edge: go by the middle
        good = (h > z - 1) & (h < z + (14 if o.get("steep") else 10)); up = np.maximum(h[good] - z, 0) if good.sum() > 5 else np.array([deep * .4]); dd = d[good] if good.sum() > 5 else np.array([deep]); peak = float(np.percentile(up, 90)); pitch = o.get("pitch") or round(float(np.clip(np.median(up / dd), .2, 1.6 if o.get("steep") else .62)), 2)
        r = dict(id=(place + "_" + id if not id[0] in "wr" or "_" in id or not id[1:].isdigit() else id), z=round(z, 2), ring=[[round(c, 2) for c in q] for q in R], sides=sides, pitch=pitch, foot=round(z - o.get("wall_down", .4), 2))
        if pitch * deep > peak + 1 and "pitch" not in o: r["top"] = round(max(.6, peak), 2)
        if o.get("tones"): r["colour"] = rnd.choice(o["tones"])
        for k in ("metal", "sheet", "chimney", "mansard", "dorm", "top"):
            if k in o: r[k] = o[k]
        if o.get("white"): r["wall"] = "ece9e0"
        out.setdefault(place, []).append(r); print(place, id, sides, "eave", r["z"], "pitch", pitch, "deep", round(deep, 1), "top", r.get("top"), "laser high", round(float(np.percentile(h, 97)), 1), "ours", round(z + min(pitch * deep, r.get("top", 99)), 1))
    check = root / "parts/roofs/roofs.check.mjs"
    for p, R in out.items():
        f = here / f"{p}_bodies.json"; save = lambda: f.write_text("[\n" + ",\n".join(map(json.dumps, R)) + "\n]\n"); save(); bad = [r["id"] for r in R if f'\n{r["id"]}: ' in subprocess.run(["node", str(check), str(f)], capture_output=True, text=True).stdout]
        if bad: R[:] = [r for r in R if r["id"] not in bad]; save(); print(p, "LEFT OUT, does not close:", *bad)


if __name__ == "__main__": main(sys.argv[1:])
