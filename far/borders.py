# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Walks along the 20 tile borders with the most street near the detailed places, Bairro Alto and Alfama, and compares the triangles with the ground. Run after build.py:
uv run -q --with numpy --with scipy --with rasterio --with pyproj --with "shapely>=2.1" python far/borders.py [how many borders]
Every half metre, on both sides of the line: the triangles on the line against those 0.6 m beside it (a ridge or a ledge) and against the measured ground (a long edge over a dip). More than 0.1 m inside a street fails."""

import json, sys
import numpy as np, shapely
from scipy.ndimage import maximum_filter
from ground import HERE, X0, Y0, sample

LIMIT, TILE = 0.1, 256
BOX = (-1100, -900, 1100, 700)  # Bairro Alto to Alfama, Praça do Comércio to Restauradores
index = json.loads((HERE / "data/index.json").read_text())
KINDS = index["kinds"]
LOW = [KINDS.index(k) for k in ("asphalt", "sett", "tram", "rail", "ballast")]
STREET = LOW[:3] + [KINDS.index(k) for k in ("tram_up", "steps", "lane", "square", "pavement")]
M = np.load(HERE / "cache/mesh.npz")
X, K = M["X"].astype(float), M["K"]
n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
c = X.mean(1)
Z = np.load(HERE / "cache/graded.npz")["z"]
WALL = maximum_filter(np.hypot(*np.gradient(Z)), 3) > 0.6  # within a metre and a half of a jump in the ground: there the triangles may jump too
m = (n[:, 2] > 1e-4) & (c[:, 0] > BOX[0] - 300) & (c[:, 0] < BOX[2] + 300) & (c[:, 1] > BOX[1] - 300) & (c[:, 1] < BOX[3] + 300)
m &= (K != KINDS.index("stone")) & (np.abs(c[:, 2] - sample(Z, c[:, 0], c[:, 1])) < 1.5)  # the ground itself: no kerb stones, no decks
X, K, n, c = X[m], K[m], n[m], c[m]
TREE = shapely.STRtree(shapely.polygons(X[:, :, :2]))


def surface(p):  # height without the 12 cm of the pavement, and the kind; the lowest triangle at each point
    z, k = np.full(len(p), np.inf), np.full(len(p), -1)
    a, b = TREE.query(shapely.points(p), "intersects")
    h = X[b, 0, 2] - ((p[a] - X[b, 0, :2]) * n[b, :2]).sum(1) / n[b, 2] - np.where(np.isin(K[b], LOW), 0, 0.12)
    o = np.argsort(-h, kind="stable")
    z[a[o]], k[a[o]] = h[o], K[b[o]]
    return z, k


found = []
s = np.arange(0.25, TILE, 0.5)
for axis in (0, 1):  # 0: lines of equal x
    for u in range((X0, Y0)[axis], BOX[2 + axis], TILE):
        for v in range((Y0, X0)[axis], BOX[3 - axis], TILE):
            if u < BOX[axis] or v < BOX[1 - axis]:
                continue
            put = lambda off: np.column_stack([np.full(len(s), u + off), v + s][:: 1 if axis == 0 else -1])
            (za, ka), (zb, kb), (zl, kl), (zr, kr) = (surface(put(o)) for o in (-0.01, 0.01, -0.6, 0.6))
            g = [sample(Z, *put(o).T) for o in (-0.6, 0, 0.6)]
            i, j = np.round(put(0) - (X0, Y0)).astype(int).T
            street = np.isin(ka, STREET) & np.isin(kb, STREET) & np.isin(kl, STREET) & np.isin(kr, STREET) & ~WALL[j, i]
            with np.errstate(invalid="ignore"):
                ledge = np.abs(za - zb)
                ridge = np.abs((za + zb) / 2 - (zl + zr) / 2 - (g[1] - (g[0] + g[2]) / 2))  # a fold that the street really has does not count
                off = np.abs((za + zb) / 2 - g[1])
            worst = np.where(street, np.maximum(np.maximum(ledge, ridge), off), 0)
            found.append((street.sum() / 2, axis, u, v, worst, put(0), ledge, ridge, off))
found.sort(key=lambda q: -q[0])
bad = 0
for metres, axis, u, v, worst, p, *parts in found[: int(sys.argv[1]) if len(sys.argv) > 1 else 20]:
    i = int(worst.argmax())
    bad += (worst > LIMIT).sum()
    print(f"{'x' if axis == 0 else 'y'} = {u:5}, from {v:5}: {metres:4.0f} m of street, {(worst > LIMIT).sum() / 2:5.1f} m over; worst {worst[i]:.2f} at {p[i, 0]:.1f}, {p[i, 1]:.1f}", "(ledge, ridge, off the ground: " + ", ".join(f"{q[i]:.2f}" for q in parts) + ")")
print(f"FAIL: {bad / 2:.1f} m of tile border more than {LIMIT} m off" if bad else "OK")
raise SystemExit(bool(bad))
