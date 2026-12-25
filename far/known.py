# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights the map knows from other people's measuring against the tops of our finished house tiles (light.py: roofs.npy). In a piece's folder: python far/known.py
The house script never reads the map's heights where the laser answers, so the two are independent."""
import json

import numpy as np
import shapely
from ground import AREA, HERE, X0, Y0, laser, sample
from osm import load

A = load()[5]
seen = laser("MDS")
top, ground = np.load(HERE / "cache/roofs.npy"), np.load(HERE / "cache/graded.npz")["z"]
rows = []
for k, (t, g) in A.items():
    if not t.get("building") and not t.get("building:part") or not t.get("height") or g.area < 100 or not AREA.contains(g.centroid):
        continue
    x0, y0, x1, y1 = np.round(np.array(g.bounds) - (X0, Y0, X0, Y0)).astype(int)
    yy, xx = np.mgrid[y0 : y1 + 1, x0 : x1 + 1]
    in_ = shapely.contains_xy(g.buffer(-1), xx + X0, yy + Y0)
    z = top[yy[in_], xx[in_]]
    rim = shapely.get_coordinates(shapely.segmentize(g.exterior, 3))
    foot = sample(ground, *rim.T)
    # the map says neither where the height was measured nor on which side the ground was read: street side low and high are both given
    rows.append((float(t["height"].split()[0].replace(",", ".")), np.percentile(z, 98) - np.median(foot), np.percentile(z, 50) - np.median(foot), foot.max() - foot.min(), round(g.area), t.get("name", ""), [round(v) for v in shapely.get_coordinates(g.centroid)[0]], k, *(np.nanpercentile(seen[yy[in_], xx[in_]], (98, 50)) - np.median(foot))))
rows.sort(key=lambda r: -r[0])
print("known   ours(top) ours(middle) laser(top) laser(middle) slope   m2  where")
for r in rows:
    print(f"{r[0]:5.1f} {r[1]:8.1f} {r[2]:10.1f} {r[8]:10.1f} {r[9]:10.1f} {r[3]:9.1f} {r[4]:6d}  {r[6]} {r[5]} {r[7]}")
d = np.array([r[1] - r[0] for r in rows])
print(json.dumps({"houses": len(d), "median": round(float(np.median(d)), 2), "within 2 m": int((abs(d) <= 2).sum()), "within 4 m": int((abs(d) <= 4).sum())}))
