# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reads the downloaded map pieces (far/cache/osm-*.json) into our metres: ways as lines, areas as polygons, streets with their widths."""

import json, math, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Polygon

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "city"))
from map import LAT, LON, B, MX, MY


def xy(lat, lon):  # city/map.py's xy, without its rounding to 0.1 m
    e, n = (np.asarray(lon) - LON) * MX, (np.asarray(lat) - LAT) * MY
    return e * math.cos(B) - n * math.sin(B), e * math.sin(B) + n * math.cos(B)


def load(*names):  # names of fetch.py's pieces; without any: all, the whole area
    nodes, ways, rels = {}, {}, {}
    for f in sorted(f for n in names or ("osm", "west", "north", "east") for f in (HERE / "cache").glob(f"{n}-*.json")):
        for e in json.loads(f.read_text())["elements"]:
            if e["type"] == "node":
                nodes[e["id"]] = e if "tags" in e or e["id"] not in nodes else nodes[e["id"]]
            elif e["type"] == "way":
                ways[e["id"]] = e if "tags" in e or e["id"] not in ways else ways[e["id"]]
            else:
                rels[e["id"]] = e
    ids = list(nodes)
    x, y = xy([nodes[i]["lat"] for i in ids], [nodes[i]["lon"] for i in ids])
    P = dict(zip(ids, zip(x, y)))
    line = lambda w: LineString([P[n] for n in w["nodes"] if n in P]) if sum(n in P for n in w["nodes"]) > 1 else None
    L = {i: g for i, w in ways.items() if (g := line(w)) is not None and g.length > 0.1}  # way id -> line
    A = {}  # 'w123' or 'r123' -> (tags, polygon)
    for i, w in ways.items():
        if "tags" in w and i in L and len(w["nodes"]) > 3 and w["nodes"][0] == w["nodes"][-1] and len(L[i].coords) > 3:
            A[f"w{i}"] = (w["tags"], shapely.make_valid(Polygon(L[i].coords)))
    for i, r in rels.items():
        parts = [L[m["ref"]] for m in r["members"] if m["type"] == "way" and m["ref"] in L]
        if parts and not (g := shapely.build_area(shapely.multilinestrings(parts))).is_empty:
            A[f"r{i}"] = (r["tags"], g)
    for k, (t, g) in A.items():  # an address with storeys but no "building" tag is a house all the same
        if k[0] == "w" and "building:levels" in t and not {"building", "building:part", "highway"} & t.keys():
            A[k] = ({**t, "building": "yes"}, g)
    T = {i: w["tags"] for i, w in ways.items() if "tags" in w and i in L}
    return nodes, P, {i: ways[i]["nodes"] for i in T}, T, L, A


def city(name):  # one of the city's open layers over the whole area, everything once
    return list({str(q["geometry"]): q for f in sorted((HERE / "cache").glob(f"city-{name}*.json")) for q in json.loads(f.read_text())}.values())


def landmarks():  # what the far versions of the landmarks cover ("stands" in hide.json): name -> ground and houses as outlines, ids of more houses
    out = {}
    for k, v in json.loads((HERE / "data/hide.json").read_text())["stands"].items():
        q = list(v.get("outlines", []))
        if "place" in v:
            q.append(json.loads((HERE.parent / f"parts/{v['place']}/place.json").read_text())["outline"])
        if "circle" in v:
            x, y, r = v["circle"]
            q.append([[x + r * math.cos(a * math.pi / 32), y + r * math.sin(a * math.pi / 32)] for a in range(64)])
        out[k] = {"ground": q, "houses": q + v.get("houses", []), "ids": v.get("ids", []), "piers": v.get("piers", []), "trees": v.get("trees", True)}
    return out


def places(fresh=False):  # what is built elsewhere in detail: name -> outline. Houses and streets are cut along it, so that one can be exchanged for the other
    if not fresh:  # as they were when build.py ran: the other sessions move their borders at any time
        return {k: Polygon(o) for k, o in json.loads((HERE / "cache/places.json").read_text()).items()}
    out = {a["name"]: a["outline"] for a in json.loads((HERE / "data/hide.json").read_text())["areas"]}
    mine = set()
    for f in sorted(HERE.parent.glob("parts/*/place.json")):
        d = json.loads(f.read_text())
        if not f.parent.name.endswith("_next"):  # a place still being rebuilt stands beside the one it replaces
            out[f"{d['name']} ({f.parent.name})" if d["name"] in mine else d["name"]] = d["outline"]  # three pieces of the Rua dos Douradores carry one name
            mine.add(d["name"])
    for f in sorted(HERE.parent.glob("parts/*/area.json")):
        d = json.loads(f.read_text())
        out.setdefault(d["name"], d["outline"])
    out |= {f"{k} {n}": q for k, v in landmarks().items() for n, q in enumerate(v["ground"])}
    out = {k: max(shapely.get_parts(shapely.make_valid(Polygon(o))), key=lambda g: g.area) for k, o in out.items() if len(o) > 2}
    out = {k: g for k, g in out.items() if g.geom_type == "Polygon"}  # parts/vehicles has an outline without area: it stands on no ground of its own
    (HERE / "cache/places.json").write_text(json.dumps({k: list(g.exterior.coords) for k, g in out.items()}))
    return out


CAR = {
    "motorway": 2,
    "trunk": 2,
    "primary": 2,
    "secondary": 2,
    "tertiary": 2,
    "unclassified": 1,
    "residential": 1,
    "living_street": 1,
    "service": 1,
    "busway": 1,
    "road": 1,
    "track": 1,
}  # usual lanes, for one direction
GONE = {"proposed", "construction", "corridor", "elevator", "platform", "razed", "abandoned", "rest_area", "bus_stop", "raceway", "services"}
SETT = ("sett", "cobble", "unhewn", "paving_stones")


def number(t, k):
    try:
        return float(str(t.get(k, "")).split(";")[0].replace("m", "").replace(",", "."))
    except ValueError:
        return None


def kind(t):  # car, walk (pedestrian street), steps, foot, or None for what is not on the open ground
    h = t.get("highway", "")
    if h in GONE or t.get("indoor") in ("yes", "area") or t.get("tunnel") in ("yes", "flooded", "culvert") or not h:
        return None
    h = h.removesuffix("_link")
    return (
        "car"
        if h in CAR
        else "walk"
        if h == "pedestrian"
        else "steps"
        if h == "steps"
        else "foot"
        if h in ("footway", "path", "cycleway", "bridleway")
        else None
    )


def width(t):  # driving lanes and parked cars in metres (narrowest, with parking on both sides if there is room)
    h = t["highway"]
    link = h.endswith("_link")
    h = h.removesuffix("_link")
    one = t.get("oneway") in ("yes", "-1") or t.get("junction") == "roundabout" or h == "motorway"
    if (w := number(t, "width")) and w > 2:
        return w, w
    lanes = number(t, "lanes") or (1 if link else CAR[h] * (1 if one or h in ("service", "track") else 2))
    each = 3.3 if h in ("motorway", "trunk", "primary", "secondary") else 3.0
    drive = lanes * each + (0.4 if lanes == 1 else 0)
    side = {"parallel": 2.0, "diagonal": 4.3, "perpendicular": 4.8}
    park, known = 0, False
    for s in ("left", "right"):
        v = t.get(f"parking:{s}", t.get("parking:both"))
        known |= v is not None
        if v in ("lane", "street_side", "half_on_kerb", "on_kerb"):
            park += side.get(t.get(f"parking:{s}:orientation", t.get("parking:both:orientation")), 2.0)
    if known:
        return drive + park, drive + park
    return drive, drive + (4.0 if h in ("residential", "unclassified", "tertiary") and not link else 0)
