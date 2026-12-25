# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The streets that reach.mjs has to prove, a point every 5 m: cache/<piece>-lines.json = {box, old: ways of today's city on the way there, new: ways of the piece, joints}.
uv run -q --with numpy --with "shapely>=2.1" --with rasterio --with pyproj python parts/roads_plan/lines.py saldanha"""

import json, sys
import shapely
from plan import CARS, FOOT, HERE, P, PIECES, W
from osm import kind, load
from shapely import Polygon

name = sys.argv[1]
piece = Polygon(PIECES[name])
x0, y0, x1, y1 = piece.bounds
box = [x0 - 100, -330, x1 + 100, y1 + 20]  # from the Baixa to the piece
D = json.loads((HERE / f"{name}.json").read_text())
no = {c["way"] for c in D["closed"]}
pts = lambda g: [[round(v, 2) for v in c] for c in shapely.get_coordinates(shapely.line_interpolate_point(g, [*range(0, int(g.length) + 1, 5), g.length]))]


def row(i, t, g, new):
    k = kind({**t, "tunnel": "no"}) if new else kind(t)
    if not k or t.get("area") == "yes" or t.get("indoor") == "yes" or g.length < 6:
        return None
    foot = t.get("foot") not in ("no", "private") and not (k == "car" and t["highway"].startswith(("motorway", "trunk"))) and not (new and "z" in D["ways"].get(str(i), {}))  # nobody walks through a road tunnel
    car = k == "car" and str(i) not in no and t.get("access", t.get("motor_vehicle")) not in ("private", "no", "customers")
    floor = D["ways"].get(str(i), {}).get("z") if new else None  # a tunnel: the pavement above does not count
    q = pts(g)
    if floor:
        floor = [min(floor, key=lambda f: abs(f[0] - x) + abs(f[1] - y))[2] for x, y in q]
    return [i, t.get("name", ""), t["highway"], bool(foot and str(i) not in no), car, q, k == "car", floor]  # last but one: a road at all, also where only some may drive


_, _, _, T, L, _ = load()
B = shapely.box(*box)
old = [r for i, t in T.items() if i in L and L[i].intersects(B) and (r := row(i, t, L[i], False))]
new = []
for i in CARS | FOOT:
    if W[i][2].intersects(piece):
        for g in shapely.get_parts(shapely.intersection(W[i][2], piece.buffer(-3))):
            if g.geom_type == "LineString" and (r := row(i, W[i][0], g, True)):
                new.append(r)
# streets that hang together with the rest only beyond the edge: they wait for the next piece
near = {}
for r in new:
    for n in W[r[0]][1]:
        if n in P and piece.buffer(1).contains(shapely.Point(P[n])):
            near.setdefault(n, []).append(r[0])
main, todo = set(), [int(j["way"]) for j in D["joints"]]
while todo:
    if (i := todo.pop()) not in main and i in W:
        main.add(i)
        todo += [k for n in W[i][1] for k in near.get(n, []) if k not in main]
beyond = [r[0] for r in new if r[0] not in main]
print(len(beyond), "ways of the piece reached only from beyond its edge, or from nowhere")
(HERE / f"cache/{name}-lines.json").write_text(json.dumps({"box": [round(v) for v in box], "old": old, "new": new, "joints": D["joints"], "edge": PIECES[name][:2], "beyond": beyond}))
km = lambda q, n: round(sum(len(r[5]) - 1 for r in q if r[n]) * 5 / 1000)
print("today's city:", km(old, 3), "km on foot,", km(old, 4), "km by car; piece:", km(new, 3), "km on foot,", km(new, 4), "km by car")
