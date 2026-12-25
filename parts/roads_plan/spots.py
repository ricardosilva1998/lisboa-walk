# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What is hard in stage 1: roads over and under each other, and where roads leave today's city.   uv run -q --with numpy --with "shapely>=2.1" python parts/roads_plan/spots.py > parts/roads_plan/cache/spots.txt"""

import collections, json, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Polygon

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "far"), str(HERE.parents[1] / "city")]
from osm import kind, xy

E = {}  # the boxes of fetch.py overlap: every thing once, with its tags
for f in sorted(HERE.glob("cache/roads*.json")):
    for e in json.loads(f.read_text())["elements"]:
        if (k := (e["type"], e["id"])) not in E or "tags" in e:
            E[k] = e
E = list(E.values())
P = {e["id"]: tuple(float(v) for v in xy(e["lat"], e["lon"])) for e in E if e["type"] == "node"}
W = {}
for e in E:
    if e["type"] == "way" and "tags" in e and sum(n in P for n in e["nodes"]) > 1:
        W[e["id"]] = (e["tags"], e["nodes"], LineString([P[n] for n in e["nodes"] if n in P]))
AREA = Polygon(json.loads((HERE.parents[1] / "far/data/index.json").read_text())["area"])
no = (None, "no")
under = lambda t: t.get("tunnel") not in no and t.get("tunnel") != "building_passage"
over = lambda t: t.get("bridge") not in no
CARS = {i for i, (t, _, _) in W.items() if t.get("highway", "").removesuffix("_link") in "motorway trunk primary secondary tertiary unclassified residential living_street service busway".split() and t.get("area") != "yes"}
FOOT = {i for i, (t, _, _) in W.items() if t.get("highway") in ("footway", "pedestrian", "steps", "path", "cycleway") and t.get("area") != "yes" and t.get("indoor") != "yes"}
RAIL = {i for i, (t, _, _) in W.items() if t.get("railway") in ("rail", "light_rail", "tram")}
at = lambda g: "%.0f, %.0f" % g.interpolate(0.5, normalized=True).coords[0]


def groups(ids):  # ways one after the other or side by side within 25 m
    ids = [i for i in ids]
    tree, root = shapely.STRtree([W[i][2] for i in ids]), list(range(len(ids)))

    def r(a):
        while root[a] != a:
            a = root[a]
        return a

    for a, b in zip(*tree.query([W[i][2] for i in ids], "dwithin", 25)):
        root[r(a)] = r(b)
    out = collections.defaultdict(list)
    for a, i in enumerate(ids):
        out[r(a)].append(i)
    return sorted(out.values(), key=lambda g: -sum(W[i][2].length for i in g))


def show(title, ids, least):
    print(f"\n## {title}")
    for g in groups(ids):
        n = sum(W[i][2].length for i in g)
        if n < least:
            continue
        names = collections.Counter()
        for i in g:
            t = W[i][0]
            names[t.get("tunnel:name") or t.get("bridge:name") or t.get("name") or t.get("ref") or t.get("highway") or t.get("railway")] += W[i][2].length
        c = shapely.union_all([W[i][2] for i in g])
        print(f"{n:6.0f} m  {len(g):3} ways  box {[round(v) for v in c.bounds]}  layers {sorted({W[i][0].get('layer', '-') for i in g})}  {', '.join(k for k, _ in names.most_common(4))}")


if __name__ == "__main__":
    region = [i for i in W if not AREA.buffer(-60).contains(W[i][2])]
    print("cars", round(sum(W[i][2].length for i in CARS if i in region) / 1000), "km, foot", round(sum(W[i][2].length for i in FOOT if i in region) / 1000), "km, rail", round(sum(W[i][2].length for i in RAIL if i in region) / 1000), "km; box", [round(v) for v in shapely.total_bounds([W[i][2] for i in region])])
    show("Car tunnels", [i for i in region if i in CARS and under(W[i][0])], 25)
    show("Car bridges", [i for i in region if i in CARS and over(W[i][0])], 25)
    show("Foot tunnels", [i for i in region if i in FOOT and under(W[i][0])], 15)
    show("Foot bridges", [i for i in region if i in FOOT and over(W[i][0])], 25)
    show("Rail bridges", [i for i in region if i in RAIL and over(W[i][0])], 25)
    print("\n## tags of car roads, share of length")
    n = collections.Counter()
    tot = 0
    for i in CARS & set(region):
        t, _, g = W[i]
        if t["highway"] == "service":
            continue
        tot += g.length
        for k in ("lanes", "width", "oneway", "surface", "turn:lanes", "lanes:psv", "bus:lanes", "sidewalk", "sidewalk:both", "parking:both", "parking:left", "parking:right", "cycleway:both", "maxspeed", "lane_markings"):
            n[k] += g.length * (k in t)
    print({k: f"{v / tot:.0%}" for k, v in n.items()}, "of", round(tot / 1000), "km without service")
    print("traffic nodes", collections.Counter(e["tags"]["highway"] for e in E if e["type"] == "node" and "highway" in e.get("tags", {})).most_common(8), "level crossings", sum(e.get("tags", {}).get("railway") == "level_crossing" for e in E if e["type"] == "node"))
    print("roundabouts", sum(W[i][0].get("junction") == "roundabout" for i in region), "kerb lines", sum(W[i][0].get("barrier") == "kerb" for i in W), "area:highway", sum("area:highway" in W[i][0] for i in W), "restrictions", sum(e["type"] == "relation" for e in E))
    print("\n## Roads that leave today's city northwards")
    b = AREA.exterior
    rows = []
    for i in CARS:
        t, _, g = W[i]
        if t["highway"] == "service" and "name" not in t:
            continue
        for q in shapely.get_parts(shapely.intersection(b, g)):
            if q.geom_type == "Point":
                rows.append((q.x, q.y, t.get("name", "-"), t["highway"], i, t.get("lanes"), t.get("bridge", ""), t.get("tunnel", "")))
    for r in sorted(rows):
        print("%.1f, %.1f" % r[:2], *r[2:])
