# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Streets, houses and border points as tables (Markdown, for NOTES.md): uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/mouraria/measure.py"""
import sys; sys.argv.append('light')
from floors import *
from outline import footprints
free = OUT.difference(houses_); print('| street | length in the place m | heights | mean slope | steepest over 5 m | width m |\n|---|---|---|---|---|---|'); rows = {}
for w in foot:
    l = LineString(w['p']).intersection(OUT)
    for g in getattr(l, 'geoms', [l]):
        if g.geom_type == 'LineString' and g.length > 6: rows.setdefault(w['tags'].get('name', w['tags']['highway'] + f" {w['id']}"), []).append(g)
for name, ls in sorted(rows.items()):
    Zs, wid, top = [], [], 0
    for g in ls:
        s = np.arange(0, g.length, 1.); p = shapely.get_coordinates(shapely.line_interpolate_point(g, s)); z = S(*p.T); Zs += [z[0], z[-1]]; top = max([top] + [abs(z[i + 5] - z[i])/5 for i in range(len(z) - 5)])
        for i in range(2, len(p) - 2, 3): d = p[i + 1] - p[i - 1]; d /= np.hypot(*d); o = np.array([-d[1], d[0]])*12; c = LineString([p[i] - o, p[i] + o]).intersection(free); wid += [q.length for q in getattr(c, 'geoms', [c]) if q.distance(Point(p[i])) < .1]
    L = sum(g.length for g in ls); climb = sum(abs(a - b) for a, b in zip(Zs[::2], Zs[1::2])); print(f"| {name} | {L:.0f} | {min(Zs):.1f} to {max(Zs):.1f} | {100*climb/L:.0f} % | {100*top:.0f} % | {np.median(wid) if wid else 0:.1f} |")
print('\n| house | middle | ground | eave | floors | m2 |\n|---|---|---|---|---|---|'); F = footprints()
for k in sorted(P['houses'], key=lambda k: -F[k][2]): p, x, y, g, e, n_ = F[k]; print(f'| {k} | {x:.0f}, {y:.0f} | {g:.1f} | {e:.1f} | {n_} | {p.area:.0f} |')
