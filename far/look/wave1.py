# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Machine check of a wave 1 piece without a browser: 20 heights of its roads against the laser (tools/height.py, not the grid the piece was made from), its edge against every neighbour's own tiles, triangles and size.
uv run -q --with numpy --with scipy --with rasterio --with pyproj --with "shapely>=2.1" python far/look/wave1.py <piece> ...      exit code 1: something is BAD"""
import gzip, json, math, pathlib, struct, sys

import numpy as np

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "far"), str(R / "tools")]
from height import height
from shapely import Polygon
from small import HERE, PIECES, seams

LOW = {"asphalt", "sett", "tram", "rail", "ballast", "tram_up"}


def rim(F, a, b, line=None):  # the drawn points along the line a, b (or on the neighbour's own edge, up to 10 cm beside it): metres from a, height without the kerb
    u, out = np.subtract(b, a) / math.dist(a, b), []
    index = json.loads((F / "data/index.json").read_text())
    down = np.array([0 if k in LOW else 0.02 if k == "pool" else 0.12 for k in index["kinds"]])
    for t in index["tiles"]:
        x = gzip.decompress((F / f"tiles/{t[0]}.tile").read_bytes())
        h = struct.unpack_from("<I", x)[0]
        n, o = json.loads(x[4 : 4 + h])["n"], 4 + h
        v = np.frombuffer(x, "<u2", 4 * n, o).reshape(-1, 4)[:, :3] * (0.01, 0.01, 0.004) + (t[1] - 128, t[2] - 128, -20)
        k = np.frombuffer(x, "u1", n, o + 10 * n)
        d = v[:, :2] - a
        s, off = d @ u, d[:, 0] * -u[1] + d[:, 1] * u[0]
        on = (np.abs(off) < 0.12) & (s > -0.05) & (s < math.dist(a, b) + 0.05) & (np.array(index["kinds"])[k] != "stone")
        if line is not None:
            on[on] = np.abs(off[on] - np.interp(s[on], *line)) < 0.03
        out.append(np.c_[s[on], v[on, 2] - down[k[on]], off[on]])
    out = np.concatenate(out)
    return out[np.argsort(out[:, 0])]


bad = 0
for p in sys.argv[1:]:
    F = R / f"far/cache/next/far-{p}"
    index = json.loads((F / "data/index.json").read_text())
    road, tri = [], 0
    for t in index["tiles"]:
        b = gzip.decompress((F / f"tiles/{t[0]}.tile").read_bytes())
        h = struct.unpack_from("<I", b)[0]
        head = json.loads(b[4 : 4 + h])
        n, m, o = head["n"], head["m"], 4 + h
        v = np.frombuffer(b, "<u2", 4 * n, o).reshape(-1, 4)
        v, a = v[:, :3] * (0.01, 0.01, 0.004) + (t[1] - 128, t[2] - 128, -20), v[:, 3].astype(float)
        k = np.frombuffer(b, "u1", n, o + 10 * n).copy()
        f = np.frombuffer(b, "<u4" if n > 65535 else "<u2", m, o + 12 * n).reshape(-1, 3)
        k[np.abs(np.abs(a / 8191 - 4) - 0.25) < 0.02] = 15  # tunnels and their ramps lie below the laser's ground
        road.append(v[f[(k[f] == 0).all(1)]].mean(1))
        tri += m // 3
    road = np.concatenate(road)
    q = road[np.random.default_rng(7).choice(len(road), 20, replace=False)]
    ground, top = height(q[:, 0], q[:, 1])
    d = q[:, 2] - ground
    d = np.where(np.abs(q[:, 2] - top) < np.abs(d), q[:, 2] - top, d)  # on a bridge: the laser's top
    off = [(q[i].round(1).tolist(), round(float(d[i]), 2)) for i in np.flatnonzero(np.abs(d) > 2)]
    km2, mb = Polygon(PIECES[p]).area / 1e6, sum(x.stat().st_size for x in F.rglob("*") if x.is_file()) / 1e6
    print(f"{p}: {mb:.2f} MB, {km2:.2f} km2, {mb / km2:.2f} MB a km2; ground {tri} triangles; heights: median {np.nanmedian(d):+.2f}, worst {np.nanmax(np.abs(d)):.2f} m, unknown {np.isnan(d).sum()}", "BAD" if off else "ok", *off)
    bad += bool(off)
    sides = list(zip(PIECES[p], PIECES[p][1:] + PIECES[p][:1]))
    for (a, b), near in zip(sides, seams(p)):
        for other in near:
            B = rim(R / "far/cache/next/far-w3" if other == HERE else R / f"far/cache/next/far-{other.parent.name}", a, b)
            A = rim(F, a, b, (B[:, 0], B[:, 2]))
            miss = []
            for P, Q in ((A, B), (B, A)):  # each point of one side: on the line that the other side draws there? Where that is a wall or a bridge, anywhere between its foot and its top
                P = P[(P[:, 0] > Q[0, 0]) & (P[:, 0] < Q[-1, 0])]
                for x, z, _ in P:
                    near_ = np.r_[Q[np.abs(Q[:, 0] - x) < 0.1, 1], np.interp([x - 0.1, x, x + 0.1], Q[:, 0], Q[:, 1])]  # 10 cm along the line do not matter
                    e = z - near_.max() if z > near_.max() else z - near_.min() if z < near_.min() else 0
                    if abs(e) > 0.05:
                        miss.append((float(e), float(x)))
            u, spots = np.subtract(b, a) / math.dist(a, b), []
            for e, x in sorted(miss, key=lambda q: -abs(q[0])):
                if all(abs(x - q[1]) > 15 for q in spots):
                    spots.append((e, x))
            print(f"   edge to {'the city' if other == HERE else other.parent.name}: {len(A)} and {len(B)} points, over 5 cm {len(miss)}", "BAD" if miss else "ok", *[(np.add(a, u * x).round(1).tolist(), round(e, 2)) for e, x in spots[:6]])
            bad += bool(miss)
sys.exit(bool(bad))
