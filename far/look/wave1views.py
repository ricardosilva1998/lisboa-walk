# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One view from above (wa_<piece>) and one at eye height in a street with many houses (we_<piece>) for every piece -> far/cache/look/wave1-views.json, which steps.mjs reads.
uv run -q --with numpy --with "shapely>=2.1" python far/look/wave1views.py"""
import json, os, pathlib, subprocess, sys

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "far")]
from small import PIECES

ONE = """
import json, sys, numpy as np, shapely
sys.path[:0] = [".", "../city"]
from osm import load
from ground import AREA, sample
_, _, _, ways, L, A = load()
z = np.load("cache/graded.npz")["z"]
homes = shapely.STRtree([g.centroid for t, g in A.values() if "building" in t and AREA.contains(g.centroid)])
best = (0,)
for i, t in ways.items():
    if t.get("highway") not in ("residential", "tertiary", "secondary") or i not in L or t.get("tunnel") or t.get("bridge") or not t.get("name"):
        continue
    q = shapely.get_coordinates(L[i])
    for a, b in zip(q[:-1], q[1:]):
        n = np.hypot(*(b - a))
        if n < 60 or not AREA.buffer(-150).contains(shapely.Point(a)) or shapely.distance(AREA.centroid, shapely.Point(a)) > 900:
            continue
        s = len(homes.query(shapely.LineString([a, a + (b - a) * min(1, 120 / n)]), "dwithin", 28))
        if s > best[0]:
            best = (s, i, t["name"], a, (b - a) / n)
s, i, name, a, d = best
eye, look = a + 6 * d, a + 56 * d
print(json.dumps([*eye.round(1).tolist(), *look.round(1).tolist(), round(float(sample(z, *look[:, None])[0]) + 5, 1), s, name]))
"""
out = {}
for p in PIECES:
    F = R / f"far/cache/small/{p}/far"
    if not (F / "cache/graded.npz").exists():
        continue
    r = subprocess.run([sys.executable, "-c", ONE], cwd=F, capture_output=True, text=True)
    if r.returncode:
        print(p, r.stderr[-300:])
        continue
    x, y, u, v, h, n, name = json.loads(r.stdout.strip().splitlines()[-1])
    P = PIECES[p]
    cx, cy = (sum(q[k] for q in P) / len(P) for k in (0, 1))
    out[f"wa_{p}"] = [[round(cx - 250), round(cy - 1150), 520], [round(cx), round(cy), 60], 24]
    out[f"we_{p}"] = [[x, y], [u, v, h], 24]
    print(p, name, n, "houses", x, y)
(R / "far/cache/look/wave1-views.json").write_text(json.dumps(out))
