# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""How far the ground along every finished place has moved between two builds, 4 cm outside its outline, every half metre. A place is fitted to one build: more than 15 cm is a step a visitor sees.
uv run -q --with numpy --with "shapely>=2.1" python far/edges.py <old far folder> <new far folder> [place ...]      --test: checks itself"""
import gzip, json, pathlib, struct, sys
import numpy as np
from shapely import Point, Polygon

ROOT = pathlib.Path(__file__).resolve().parent.parent


def read(folder, box):  # the triangles of the ground as the page loads them, upright faces left out
    d = json.loads((folder / "data/index.json").read_text())
    S, out = d["tile"], []
    for t in d["tiles"]:
        if not (box[0] - 30 < t[1] + S and t[1] < box[2] + 30 and box[1] - 30 < t[2] + S and t[2] < box[3] + 30):  # its south-west corner
            continue
        b = gzip.decompress((folder / f"tiles/{t[0]}.tile").read_bytes())
        h = struct.unpack_from("<I", b)[0]
        j = json.loads(b[4 : 4 + h])
        n, m, o = j["n"], j["m"], 4 + h
        p = np.frombuffer(b, "<u2", 4 * n, o).reshape(-1, 4)[:, :3].astype(float)
        q = p[np.frombuffer(b, "<u4" if n > 65535 else "<u2", m, o + 12 * n).reshape(-1, 3)]
        out.append(np.stack([q[..., 0] / 100 - 128 + t[1], q[..., 1] / 100 - 128 + t[2], q[..., 2] / 250 - 20], -1))
    return np.concatenate(out) if out else None


class Ground:
    def __init__(self, T):
        u, v = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        self.T = T[np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) > 2e-3]
        self.cells = {}
        lo, hi = np.floor(self.T[:, :, :2].min(1) / 4).astype(int), np.floor(self.T[:, :, :2].max(1) / 4).astype(int)
        for i, (a, b) in enumerate(zip(lo, hi)):
            for x in range(a[0], b[0] + 1):
                for y in range(a[1], b[1] + 1):
                    self.cells.setdefault((x, y), []).append(i)

    def at(self, x, y):  # every height there, a bridge and the ground under it
        t = self.T[self.cells.get((int(np.floor(x / 4)), int(np.floor(y / 4))), [])]
        if not len(t):
            return []
        a, u, v = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        d = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        px, py = x - a[:, 0], y - a[:, 1]
        r, s = (px * v[:, 1] - py * v[:, 0]) / d, (u[:, 0] * py - u[:, 1] * px) / d
        m = (r > -1e-4) & (s > -1e-4) & (r + s < 1 + 1e-4)
        return (a[m, 2] + r[m] * u[m, 2] + s[m] * v[m, 2]).tolist()


def edge(outline, step=0.5, out=0.04):
    o = Polygon(outline)
    e = o.exterior
    for d in np.arange(0, e.length, step):
        a, b = (np.array(e.interpolate(q).coords[0]) for q in (d, (d + 0.05) % e.length))
        u = (b - a) / max(np.hypot(*(b - a)), 1e-9)
        w = np.array([-u[1], u[0]]) * out
        yield a, a - w if o.contains(Point(a + w)) else a + w


def test():  # the same ground gives 0, ground 20 cm higher is found on every point, beside it there is none
    T = np.array([[[0, 0, 1.0], [10, 0, 1], [10, 10, 1]], [[0, 0, 1], [10, 10, 1], [0, 10, 1]]])
    a, b = Ground(T), Ground(T + [0, 0, 0.2])
    d = [abs(a.at(*q)[0] - b.at(*q)[0]) for _, q in edge([[2, 2], [8, 2], [8, 8], [2, 8]])]
    assert len(d) == 48 and abs(min(d) - 0.2) < 1e-6 and a.at(20, 20) == []
    print("OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        sys.exit(test())
    old, new, *names = sys.argv[1:]
    names = names or sorted(f.parent.name for f in ROOT.glob("parts/*/place.json"))
    outlines = {n: json.loads((ROOT / f"parts/{n}/place.json").read_text()).get("outline") for n in names}
    outlines = {n: o for n, o in outlines.items() if o}
    for n, o in outlines.items():
        box = Polygon(o).bounds
        T = [read(pathlib.Path(f), box) for f in (old, new)]
        if T[0] is None or T[1] is None:
            print(f"{n:16} outside the map")
            continue
        A, B = map(Ground, T)
        rows, bare = [], 0
        for a, q in edge(o):
            za, zb = A.at(*q), B.at(*q)
            bare += bool(za) and not zb
            if za and zb:
                rows.append((min(abs(i - j) for i in za for j in zb), *np.round(a, 1)))
        rows.sort(reverse=True)
        bad = [r for r in rows if r[0] > 0.15]
        print(f"{n:16} {len(rows):5} points, worst {rows[0][0] * 100 if rows else 0:5.0f} cm, {len(bad):4} over 15 cm, {bare} without ground |", " ".join(f"{r[0]:.2f}@({r[1]:.0f},{r[2]:.0f})" for r in bad[:: max(1, len(bad) // 5)][:6]))
