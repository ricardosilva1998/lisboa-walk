# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roofs ordered by the riverside (ORDERS.md of alcantara and rocha): uv run -q --with numpy --with shapely --with rasterio --with pyproj python parts/roofs/data/riverside.py -> alcantara.json, rocha.json.
Outline and eaves from their data/footprints.json, slope from the laser. Houses: low hips, faded red tiles. Sheds: low gable, grey ribbed sheet, a row of flat skylights on both slopes."""
import json, pathlib, random, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
here = pathlib.Path(__file__).resolve().parent; root = here.parents[2]; sys.path[:0] = [str(root / "tools"), str(root / "parts/roofs")]
from height import height
from make import grid
ORDER = {"alcantara": ("98709803 98709805 98709790 247938381", "155614384 155614364 98709816 98960359 98960372"), "rocha": ("155614371 155614373 155614377 155614392 155614394 155614411 155614412", "155614393 1299150370 155614400 155614366 155614387 155614395 98709804 386884184")}
RACK = {"155614393": 1, "1299150370": 2, "155614400": 3}      # port sheds: open steel canopy along the outer long side (photo riverside-200); which side of 155614400 is a guess, the road side
FADED = ["a8705a", "b17a62", "a26a58"]; jobs = []
for place, (tiled, sheds) in ORDER.items():
    H = {str(h["id"]): h for h in json.loads((root / f"parts/{place}/data/footprints.json").read_text())}
    for k in (tiled + " " + sheds).split():
        if k not in H: print(place, k, "not in houses.json"); continue
        p = shapely.geometry.polygon.orient(Polygon(H[k]["ring"]).simplify(.35)); jobs.append((place, k, k in sheds.split(), H[k], p, *grid(p)))
scan = height(np.concatenate([j[5] for j in jobs]), np.concatenate([j[6] for j in jobs]))[1]; at = 0; out = {p: [] for p in ORDER}
for place, k, shed, h, p, X, Y in jobs:
    seen = scan[at:(at := at + len(X))] - h["eaves"]; R = [list(q) for q in p.exterior.coords[:-1]]; n = len(R); L = [np.hypot(R[(i + 1) % n][0] - R[i][0], R[(i + 1) % n][1] - R[i][1]) for i in range(n)]; rnd = random.Random(k); d = np.array(R[(int(np.argmax(L)) + 1) % n]) - R[int(np.argmax(L))]; d /= np.hypot(*d)
    cross = [abs((np.array(R[(i + 1) % n]) - R[i]) @ d) < .5 * L[i] for i in range(n)]; sides = "".join("g" if shed and c else "e" for c in cross)
    free = [LineString([R[i], R[(i + 1) % n]]) for i in range(n) if sides[i] == "e"]; D = np.min([shapely.distance(l, shapely.points(X, Y)) for l in free], axis=0); ok = (D > 1.5) & np.isfinite(seen) & (seen > -1) & (seen < 9)
    half = float(D.max()); peak = float(np.percentile(seen[ok], 92)) if ok.sum() > 8 else half * .3; pitch = round(float(np.clip(peak / half, .08 if shed else .2, .5)), 2)
    r = dict(id="w" + k, z=round(h["eaves"], 2), ring=[[round(c, 2) for c in q] for q in R], sides=sides, pitch=pitch, foot=round(h["eaves"] - .5, 2), colour=rnd.choice(FADED))
    if not shed and pitch * half > peak + 1: r['top'] = round(max(1., peak), 2)      # wide and nearly flat: a low cap where the laser ends
    if shed:
        r.update(metal=True, sheet=rnd.choice(["9a9d9c", "a3a29c", "8f9494"]), chimney=[]); r["light"] = [[round(float(x), 1), round(float(y), 1), 2.4, 4.4] for x, y in ((q.x, q.y) for i in range(n) if sides[i] == "e" and L[i] > 12 for t in np.arange(6, L[i] - 5, 9) for q in [Point(*(np.array(R[i]) + (np.array(R[(i + 1) % n]) - R[i]) / L[i] * t + np.array([-(R[(i + 1) % n][1] - R[i][1]), R[(i + 1) % n][0] - R[i][0]]) / L[i] * half * .5))] if p.buffer(-2).contains(q))][:40]
    if k in RACK: r["rack"] = [[RACK[k]]]
    out[place].append(r); print(place, k, "shed" if shed else "house", n, "corners", [round(v) for v in p.bounds], sides, "half", round(half, 1), "laser", round(peak, 1), "pitch", pitch, "lights", len(r.get("light", [])))
for place, R in out.items(): (here / f"{place}.json").write_text("[\n" + ",\n".join(map(json.dumps, R)) + "\n]\n")
