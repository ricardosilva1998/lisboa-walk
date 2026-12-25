# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Draws a stretch of a piece's plan: python3 ... parts/roads_plan/show.py saldanha out.png x0 y0 x1 y1 [x0 y0 x1 y1 ...]   (needs matplotlib)
grey: road from our width, yellow: the usual width where the map draws no kerb, blue: tunnel, green: islands, red: kerbs of the map, black: blocks"""

import json, sys
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from plan import *

name, to, *c = sys.argv[1:]
D = json.loads((HERE / f"{name}.json").read_text())
blocks = [LineString(np.column_stack(xy(np.array(r)[:, 1], np.array(r)[:, 0]))) for f in json.loads((HERE / f"cache/blocks-{name}.json").read_text()) for r in f["geometry"]["rings"]]
views = np.array(c, float).reshape(-1, 4)
fig, axes = plt.subplots(1, len(views), figsize=(11 * len(views), 11))
for ax, (x0, y0, x1, y1) in zip(np.atleast_1d(axes), views):
    B = shapely.box(x0, y0, x1, y1)

    def fill(g, col, z=1):
        for q in shapely.get_parts(g):
            if q.geom_type == "Polygon":
                ax.fill(*q.exterior.xy, color=col, zorder=z, lw=0)

    for i in CARS:
        t, _, g = W[i]
        if not g.intersects(B):
            continue
        e = D["ways"].get(str(i), {})
        w = e.get("width") or width(t)[0]
        off = e.get("off", 0)
        fill((shapely.offset_curve(g, off) if abs(off) > 0.05 else g).buffer(w / 2, cap_style="flat"), "#9ac" if "z" in e else "#999" if "width" in e else "#db6", 3 if "z" in e else 1)
    for q in D["islands"]:
        fill(Polygon(q), "#5b5", 2)
    for i in W:
        if W[i][0].get("barrier") == "kerb" and W[i][2].intersects(B):
            ax.plot(*W[i][2].xy, color="r", lw=0.8, zorder=5)
    for g in blocks:
        if g.intersects(B):
            ax.plot(*g.xy, color="k", lw=0.8, zorder=5)
    ax.set_xlim(x0, x1), ax.set_ylim(y0, y1), ax.set_aspect("equal")
fig.tight_layout()
fig.savefig(to, dpi=70)
