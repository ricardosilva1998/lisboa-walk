# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Street fronts of the houses nobody had built, as a table for the house-row brief.  uv run -q --with numpy --with shapely python parts/nova_do_almada/fronts.py"""
import json, pathlib
import numpy as np
from shapely.geometry import LineString, Point
exec((pathlib.Path(__file__).parent / 'plan.py').read_text().split("N = {")[0])   # LINE, ROW, EAST, B (map footprints)
F = json.loads((R / 'far/data/houses.json').read_text()); F = F.get('houses', F)
S = np.load(H / 'cache/scan.npz')['ground']; street = LineString(LINE)
for k in EAST + ['1384328']:
    p = list(B[k].exterior.coords)[:-1]; d = [street.distance(Point(q)) for q in p]
    near = [q for q, v in zip(p, d) if v < min(d) + 2]
    a, b = max(near, key=lambda q: q[1]), min(near, key=lambda q: q[1])
    if k == '1384328': a, b = b, a                                                        # west side: left end is south
    out = -1 if k != '1384328' else 1                                                      # towards the street
    z = [S[int(round((a[1] + (b[1] - a[1]) * t + 560) / .5)), int(round((a[0] + (b[0] - a[0]) * t + out * .8 + 170) / .5))] for t in np.linspace(0, 1, 9)]
    print(f"{k} a [{a[0]:.2f}, {a[1]:.2f}] b [{b[0]:.2f}, {b[1]:.2f}] width {np.hypot(a[0]-b[0], a[1]-b[1]):.1f} top {F[k][3] if k in F else '?'} floors {F[k][4] if k in F else '?'} z {' '.join(f'{v:.2f}' for v in z)}")
