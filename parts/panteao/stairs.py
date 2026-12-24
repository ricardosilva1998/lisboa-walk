# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Both stairs of the light version, foot by foot: from the simple city's street up the wide stair and up the podium. Fails on a gap over 6 cm, a step over 40 cm (the page climbs 1.1 m) or a wall in the way.
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/panteao/stairs.py      (after floor.py)"""
import sys, pathlib, io, contextlib, json, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.argv = sys.argv[:1]
with contextlib.redirect_stdout(io.StringIO()): import seam as S
import shapely
F = S.F; d = np.load(F.HERE/'cache/floor.npz'); A = np.concatenate([d[k] for k in d.files]).astype(float); m = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); A = A[m[:, 2] > .3*np.linalg.norm(m, axis=1)]; WALLS = json.loads((F.HERE/'data/walk.json').read_text())['walls']
def walk(name, a, b, grid=.03):
    a, b = np.array(a, float), np.array(b, float); n = int(np.hypot(*(b - a))/grid); z = None; gap = most = 0; out = 0; hit = []
    box = (min(a[0], b[0]) - 3, max(a[0], b[0]) + 3, min(a[1], b[1]) - 3, max(a[1], b[1]) + 3); near = lambda T: T[(T[:, :, 0].max(1) > box[0]) & (T[:, :, 0].min(1) < box[1]) & (T[:, :, 1].max(1) > box[2]) & (T[:, :, 1].min(1) < box[3])]; O, C = near(A), near(S.T); L = shapely.LineString([a, b])
    for k in range(n + 1):
        p = a + (b - a)*k/n; h = [q[0] for q in (S.at(O, *p) if shapely.contains_xy(F.out, *p) else S.at(C, *p))]; h = [q for q in h if z is None or q < z + 1.1]
        if not h: out += grid; gap = max(gap, out); continue
        out = 0; most = max(most, abs(max(h) - z)) if z is not None else 0; z = max(h)
        for x0, y0, x1, y1, z0, z1 in WALLS:
            if z0 < z + 1.6 and z1 > z + .3 and shapely.distance(shapely.LineString([(x0, y0), (x1, y1)]), shapely.Point(p)) < .02 and (not hit or hit[-1] != (x0, y0)): hit.append((x0, y0))
    ok = gap <= .06 and most <= .40 and not hit; print('ok  ' if ok else 'BAD ', name, f'widest gap {100*gap:.0f} cm, highest step {100*most:.0f} cm, walls {len(hit)}, ends at {z:.2f}'); return ok
ok = [walk(f'wide stair, {t} m from its north side', F.at(11, t), F.at(-3, t)) for t in (.3, 2, 5, 8, 11, 14, 15.7)]
for g in (-100, -75, -50, -25, 0, 25, 50, 75, 100): r = np.radians(g); ok.append(walk(f'podium, {g} degrees', F.W(-26 - 17*np.cos(r)*.8, 21*np.sin(r)) if abs(g) < 80 else F.W(-24, 23.5*np.sign(g)), F.W(-26 - 8*np.cos(r), 14*np.sin(r)) if abs(g) < 80 else F.W(-24, 18.4*np.sign(g))))
raise SystemExit(0 if all(ok) else 1)
