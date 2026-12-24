# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roofs of a place built with parts/chiado/rows.js, from what is there: fronts (data/houses.json), outlines (map), heights (laser scan).
uv run -q --with numpy --with shapely --with rasterio --with pyproj python parts/roofs/make.py fanqueiros [--out file]      writes parts/roofs/data/<place>.json and names the houses it left out
A front that carries a new roof gets bare: true (rows.js does that by itself from the list): then city/build.js leaves its own roof, gables, back, dormers and chimneys out."""
import json, os, pathlib, random, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "far")]
import numpy as np, shapely
from shapely import LineString, Point, Polygon
import osm
from height import height

NODE = "const { complete } = await import('./parts/chiado/rows.js'); const { readFileSync } = await import('node:fs'); console.log(JSON.stringify(JSON.parse(readFileSync(process.argv[1])).map(complete).map(({ id, a, b, z, base, eave, roof, crown, dorm, bays, corner, tops, hotel, plaster, back, lane }) => ({ id, a, b, z, base, eave, roof, crown, dorm, bays, corner, tops, hotel, plaster, back, lane }))))"
TOPS = "const { shape } = await import('./parts/roofs/roofs.js'); const { readFileSync } = await import('node:fs'); console.log(JSON.stringify(JSON.parse(readFileSync(0)).map(r => Math.max(...shape(r).faces.flatMap(f => f.P.map(p => p[2]))) - r.z)))"      # how far each roof rises over its wall
OTHERS = "const { complete } = await import('./parts/chiado/rows.js'); const { readFileSync } = await import('node:fs'); const out = []; for (const p of process.argv.slice(1)) { const L = JSON.parse(readFileSync(`parts/${p}/data/houses.json`)); if (Array.isArray(L)) for (const h of L) try { const f = complete(h); if (f.a?.length === 2 && f.b?.length === 2 && Number.isFinite(f.base + f.eave)) out.push({ place: p, id: f.id, a: f.a, b: f.b, z: f.z, base: f.base, eave: f.eave, roof: f.roof, crown: f.crown, dorm: f.dorm, bays: f.bays ?? [], plaster: f.plaster }); } catch {} } console.log(JSON.stringify(out))"      # fronts of all other places: a corner house often has fronts in two streets
HAND = json.loads((ROOT / "parts/roofs/data/hand.json").read_text())
LEAN = {"bairro_alto"}      # hundreds of roofs: plain chimneys, no aerials (`lean` in roofs.js)
SHEETS = ["dcdad2", "dcdad2", "c9cbc8", "41503f", "8d9292"]  # side walls of dormers: mostly white corrugated sheet


def along(front, p):  # metres along the front, metres behind it
    a, b = np.array(front["a"]), np.array(front["b"]); u = (b - a) / np.hypot(*(b - a)); d = np.asarray(p, float) - a
    return d @ u, d @ np.array([-u[1], u[0]])


def rings(poly):  # an outline without corners that nobody sees, anticlockwise
    p = poly if poly.geom_type == "Polygon" else max(shapely.get_parts(poly), key=lambda q: q.area)
    q = Polygon(p.exterior).simplify(.25); return [list(c) for c in shapely.geometry.polygon.orient(q).exterior.coords[:-1]]


def lies(f, p, q):  # does the front stand on the side p to q, and from where to where on it
    (s0, d0), (s1, d1) = along(f, p), along(f, q); F = np.hypot(*(np.array(f["b"]) - f["a"]))
    if (max(abs(d0), abs(d1)) < .9 or max(abs(d0), abs(d1)) < 1.6 and abs(d0 - d1) < .3) and s1 > s0 and min(s1, F) > max(s0, 0): return max(s0, 0) - s0, min(s1, F) - s0


def split(R, fronts):  # a front that covers only a part of a side: a corner at its end, so that our wall stands beside it and not on it
    out = []
    for p, q in zip(R, R[1:] + R[:1]):
        P, Q = np.array(p), np.array(q); L = np.hypot(*(Q - P)); got = sorted(g for f in fronts if (g := lies(f, P, Q))); out.append(p)
        ends = [t for i, (a, b) in enumerate(got) for t, free in ((a, a - max([0, *(e for _, e in got[:i])])), (b, min([L, *(c for c, _ in got[i + 1:])]) - b)) if free > .8]
        out += [[float(c) for c in P + (Q - P) * t / L] for t in sorted(ends)]
    return out


def grid(poly):
    x0, y0, x1, y1 = poly.bounds; return [c.ravel() for c in np.meshgrid(np.arange(x0 + .5, x1, 1.), np.arange(y0 + .5, y1, 1.))]


def roof(way, fronts, poly, near, X, Y, scan, mates=()):      # mates: fronts another place built on the same house
    own = fronts; fronts = [*fronts, *mates]
    R = split(rings(poly), fronts); n = len(R); rnd = random.Random(way); z = max(f["base"] + f["eave"] for f in fronts); low = min(f["base"] + f["eave"] for f in fronts); sides, dorm, at, built = "", [], {}, {}
    for i in range(n):
        p, q = np.array(R[i]), np.array(R[(i + 1) % n]); L = np.hypot(*(q - p)); best, share, got = None, 0, []      # one side may be built of several fronts
        for f in fronts:
            if (o := lies(f, p, q)) and (o := o[1] - o[0]) > .3:
                got.append((f, o))
                if o > share: best, share = f, o
        if best and sum(o for _, o in got) > .5 * L: at[i] = best; built[i] = [f for f, _ in got]; sides += "n" if best.get("crown") or best["roof"] not in ("tile", "mansard", "attic") else "e"; continue
        k = [p + (q - p) * t for t in (.1, .3, .5, .7, .9)]; sides += "p" if sum(any(g.distance(Point(c)) < .7 for g in near) for c in k) > 2 else "b"
    if not at: return None, "no front lies on its outline"
    kept = [*R]
    for i, f in at.items():      # the corners on the front's own line, or a dark slot stays between its wall and ours
        for j in (i, (i + 1) % n):
            s0, d0 = along(f, R[j]); q = np.array(R[j]) - d0 * along(f, np.array(f["a"]) + [1, 0])[1] * np.array([1., 0]) - d0 * along(f, np.array(f["a"]) + [0, 1])[1] * np.array([0, 1.]); R[j] = [float(c) for c in q]
    if not Polygon(R).is_valid: R = kept      # not rings(poly): split() has added corners, the sides are counted with them
    free = [LineString([R[i], R[(i + 1) % n]]) for i in range(n) if sides[i] != "p"]; spots = shapely.points(X, Y)
    D = np.where(shapely.contains(Polygon(R), spots), np.min([shapely.distance(l, spots) for l in free], axis=0), 0); m = D > 1.5
    r = dict(id=way, fronts=[f["id"] for f in own], z=round(z, 2), ring=[[round(c, 2) for c in p] for p in R], sides=sides, foot=round(min(min(f["z"]) if isinstance(f["z"], list) else f["z"] for f in fronts) - .6, 2)); kind = max((f["roof"] for f in at.values()), key=["tile", "parapet", "mansard", "attic"].index if all(f["roof"] in ("tile", "parapet", "mansard", "attic") for f in at.values()) else str)
    deep, up = float(D.max()), None
    if m.sum() > 8:
        h = scan[m] - z; ok = np.isfinite(h) & (h > -2) & (h < 9)
        if ok.sum() > 8: up = h[ok]; dd = D[m][ok]
    steep = {"mansard": (2.2, .95), "attic": (2.5, .35)}.get(kind); r["pitch"] = .45
    if steep: r["mansard"] = steep; r["pitch"] = .3; r["metal"] = rnd.random() < .25 or kind == "attic"; r.update({"sheet": "565a5e"} if kind == "attic" else {})
    if up is not None and not steep:
        r["pitch"] = round(float(np.clip(np.median(up / dd), .3, .62)), 2); peak = float(np.percentile(up, 85))
        if peak < .6 * r["pitch"] * deep: r["top"] = round(max(.5, peak), 2)
    elif deep * r["pitch"] > 5: r["top"] = 4.
    if up is not None: r["seen"] = round(float(np.percentile(up, 95)), 1)
    if "DEBUG" in __import__("os").environ: print(way, "deep", round(deep, 1), "pitch", r["pitch"], "rise", round(deep * r["pitch"], 1), "top", r.get("top"), "laser 50/85/95 %", None if up is None else np.percentile(up, [50, 85, 95]).round(1))
    solid = lambda j: sides[j % n] != "p"
    for i, f in ((i, f) for i in at for f in built[i]):
        gap = min([b - a for a, b in zip(f["bays"], f["bays"][1:])] or [3]); w = min(1.75, gap - .45); L = np.hypot(*(np.array(R[(i + 1) % n]) - R[i])); s0 = along(f, R[i])[0]; hip = rnd.random() < .35; tone = rnd.choice(SHEETS)
        for k in f.get("dorm") or []:
            t = f["bays"][k] - s0 if isinstance(k, int) and k < len(f["bays"]) else -1; edge = lambda j: w / 2 + (2.2 if solid(j) else .45)
            if w > 1.1 and edge(i - 1) < t < L - edge(i + 1): dorm.append(dict(side=i, at=round(float(t), 2), kind="hip" if hip else "gable", w=round(w, 2), h=1.7 if steep else 1.6, colour=tone))
    if dorm: r["dorm"] = dorm
    strips = []      # a front that ends lower than the roof's edge gets a strip of its own plaster up to it
    for i in at:
        p, q = np.array(R[i]), np.array(R[(i + 1) % n]); L = np.hypot(*(q - p))
        for f in built[i]:
            top = f["base"] + f["eave"]; t0, t1 = [float(np.clip((np.array(c) - p) @ (q - p) / L, 0, L)) for c in (f["a"], f["b"])]
            if z - top > .15 and t1 - t0 > .5: strips.append([i, round(t0, 2), round(t1, 2), round(top - .1, 2), f["plaster"] or "d9d4c8"])
    if strips: r["low"] = strips
    c = [(x, y) for x, y, d in zip(X, Y, D) if 1.6 < d < 4.5 and Polygon(R).exterior.distance(Point(x, y)) > 1.2]
    if c and not steep and rnd.random() < .45: x, y = rnd.choice(c); r["light"] = [[round(float(x), 1), round(float(y), 1), .8, 1.1]] if not any(np.hypot(x - R[q["side"]][0] - (np.array(R[(q["side"] + 1) % n]) - R[q["side"]])[0] / max(.1, np.hypot(*(np.array(R[(q["side"] + 1) % n]) - R[q["side"]]))) * q["at"], y - R[q["side"]][1] - (np.array(R[(q["side"] + 1) % n]) - R[q["side"]])[1] / max(.1, np.hypot(*(np.array(R[(q["side"] + 1) % n]) - R[q["side"]]))) * q["at"]) < 5 for q in dorm) else []
    if c and rnd.random() < .4: x, y = rnd.choice(c); r["aerial"] = [[round(float(x), 1), round(float(y), 1), round(rnd.uniform(1.6, 2.6), 1)]]
    return r, f"fronts end at different heights: {low:.1f} to {z:.1f}" if z - low > .5 else ""


def main(place, out):
    src = ROOT / f"parts/{place}/data/houses.json"; F = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", NODE, str(src)], cwd=ROOT)); A = {k: g for k, (t, g) in osm.load()[5].items() if "building" in t or "building:part" in t}; houses = {}; left = []; city = src.with_name("city.json")
    if city.exists(): A.update({"r" + h["id"]: g for h in json.loads(city.read_text()).get("houses", []) if (g := Polygon(h["ring"]).buffer(0)).geom_type == "Polygon" and g.area > 4})      # places outside the map file: houses of the city's register, named by its numbers
    keys = list(A); tree = shapely.STRtree(list(A.values())); R = []; jobs = []
    for f in F:      # the way number in its name, else the outline a metre behind the front
        way = (re.match(r"[wr]?(\d{6,})", f["id"]) or [0, ""])[1]; key = next((k for k in ("w" + way, "r" + way) if way and k in A), None)
        if not key: a, b = np.array(f["a"]), np.array(f["b"]); u = (b - a) / np.hypot(*(b - a)); hit = tree.query(Point((a + b) / 2 + np.array([-u[1], u[0]])), "within"); key = keys[min(hit, key=lambda k: A[keys[k]].area)] if len(hit) else None
        if key: houses.setdefault(key, []).append(f)
        else: left.append((f["id"], "no outline on the map"))
    walk = {*json.loads((ROOT / "app/places.json").read_text()), *os.environ.get("WITH", "").split(",")}      # only places that stand in the walk: without their front a side needs our wall. WITH=madalena,... adds what joins in the same release
    rest = sorted(p.parts[-3] for p in ROOT.glob("parts/*/data/houses.json") if p.parts[-3] != place and p.parts[-3] in walk); G = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", OTHERS, *rest], cwd=ROOT)); lines = shapely.STRtree([LineString([g["a"], g["b"]]) for g in G]); done = {}
    for p in rest:      # houses that a neighbouring street already roofs
        f = ROOT / f"parts/{p}/data/roofs.json"; order = os.environ.get("WITH", "").split(",")
        if not f.exists() and p in order[:order.index(place) if place in order else 0]: f = ROOT / f"parts/roofs/data/{p}.json"      # both lists new: the place named first in WITH roofs the shared house
        if f.exists(): done.update({r["id"]: (p, r["z"]) for r in json.loads(f.read_text()) if "ring" in r})
    for way, fronts in houses.items():
        poly = A[way]; mates = []; top = max(f["base"] + f["eave"] for f in fronts)
        if way in done:
            p, z = done[way]      # shortcut: without that place loaded the house has no roof, matters once places load further apart
            if top - z > 1.6: left.append((way, f"stands {top - z:.1f} m over the roof of {p}: keeps its old roof")); continue      # else its front would stand there alone
            R.append(dict(id=way, fronts=[f["id"] for f in fronts], by=p)); left.append((way, f"its roof comes from {p}")); continue
        for k in lines.query(poly.buffer(1.6), "intersects"):
            g = G[k]; a, b = np.array(g["a"]), np.array(g["b"]); u = (b - a) / max(.01, np.hypot(*(b - a))); mid = (a + b) / 2
            if g["id"] in {f["id"] for f in fronts} or not poly.contains(Point(mid + np.array([-u[1], u[0]]) * 2)) or poly.exterior.distance(Point(mid)) > 1.6: continue
            if g["base"] + g["eave"] - top > 1.6: poly = max(shapely.get_parts(poly.difference(LineString([a - u, b + u]).buffer(5, cap_style="flat"))), key=lambda q: q.area); left.append((way, f"front {g['id']} of {g['place']} stands {g['base'] + g['eave'] - top:.1f} m higher: our roof ends 5 m behind it"))
            else: mates.append(g)
        if any(f.get("tops") or f.get("hotel") for f in fronts): left.append((way, "own roof storey, stays as it is")); continue
        for f in fronts:      # the built front wins over the map: what of the outline lies before it in the street goes, or our side wall would hide its windows
            a, b = np.array(f["a"], float), np.array(f["b"], float); u = (b - a) / np.hypot(*(b - a)); out_ = np.array([u[1], -u[0]]) * 12; before = Polygon([a, b, b + out_, a + out_]); cut = poly.intersection(before)
            if cut.area > .5 and max((along(f, c)[1] * -1 for g in shapely.get_parts(cut) if g.geom_type == "Polygon" for c in g.exterior.coords), default=0) > .35: poly = max(shapely.get_parts(poly.difference(before)), key=lambda g: g.area)
        near = [A[keys[k]] for k in tree.query(poly.buffer(1)) if keys[k] != way and A[keys[k]].intersection(poly).area < .3 * poly.area]; jobs.append((way, fronts, poly, near, *grid(poly), mates))
    if not jobs: sys.exit(f"{place}: no house of its houses.json can take a roof (no fronts yet?)")
    scan = height(np.concatenate([j[4] for j in jobs]), np.concatenate([j[5] for j in jobs]))[1]; k = 0      # the laser once for all: each call reads its whole pictures
    for j in jobs:
        r, note = roof(*j[:6], scan[k:(k := k + len(j[4]))], j[6]); way = j[0]
        if r: R.append({**r, **({"lean": True} if place in LEAN else {}), **{k: v for k, v in HAND.get(way, {}).items() if k != "photo"}})
        if note: left.append((way, note))
    whole = R; R = [r for r in R if "ring" in r]
    # a wide house whose outline is covered by several pieces can rise far over what the laser saw: flatter then
    tops = json.loads(subprocess.run(["node", "--input-type=module", "-e", TOPS], cwd=ROOT, input=json.dumps(R), capture_output=True, text=True, check=True).stdout)
    left += [(r["id"], "LEFT OUT, its outline gives no roof") for r, t in zip(R, tops) if t is None]; R, tops = [r for r, t in zip(R, tops) if t is not None], [t for t in tops if t is not None]
    for r, rise in zip(R, tops):
        seen, steep = r.pop("seen", 6.), r.get("mansard", [0])[0]
        if rise > seen + 1.2 and rise > steep + .5: r["pitch"] = round(max(.2, r["pitch"] * max(.8, seen - steep) / (rise - steep)), 2); print("  ", r["id"], f"rises {rise:.1f} m, laser {seen:.1f}: pitch now {r['pitch']}") if "DEBUG" in __import__("os").environ else None
        for q in r.get("dorm", []) if not steep else []: q["h"] = round(min(q["h"], max(1.15, 3.4 * r["pitch"])), 2)      # on a flat roof a tall dormer runs back for ever
    save = lambda: out.write_text("[\n" + ",\n".join(json.dumps(r) for r in R) + "\n]\n")
    def wrong():
        save(); c = subprocess.run(["node", "parts/roofs/roofs.check.mjs", str(out)], cwd=ROOT, capture_output=True, text=True); bad = re.findall(r"^([wr]\d+): (.*)", c.stdout, re.M)
        if c.returncode and not bad: sys.exit(f"{place}: the check itself failed\n{c.stderr[-600:]}")
        return bad
    if bad := dict(wrong()):      # what does not close is made plain, and left out if that does not help
        for r in R:
            if r["id"] in bad: r.pop("dorm", 0); r["chimney"] = []; left.append((r["id"], bad[r["id"]] + ": without dormers and chimneys"))
        if bad := dict(wrong()): R[:] = [r for r in R if r["id"] not in bad]; left += [(k, "LEFT OUT, " + v) for k, v in bad.items()]
        assert not wrong()
    out.write_text("[\n" + ",\n".join(json.dumps(r) for r in [*R, *(r for r in whole if "ring" not in r)]) + "\n]\n")
    print(f"{place}: {len(R)} roofs for {len(houses)} houses ({len(F)} fronts), {out.stat().st_size / 1000:.0f} kB"); [print("  ", *l) for l in left]


if __name__ == "__main__": main(sys.argv[1], pathlib.Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else ROOT / f"parts/roofs/data/{sys.argv[1]}.json")
