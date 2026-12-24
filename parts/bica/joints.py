# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground against the simple city's along our outline: prints where they differ by more than 12 cm.   $U parts/bica/joints.py [--all]   (after paving.py)"""
import numpy as np, json, shapely
import place, lines, tiles
F = np.load(place.H / 'cache/floors.npz'); T, M = F['T'].astype(float), F['M']; up = lambda T: T[np.abs((n := np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9]
ours, city = lines.Height(up(T[~np.isin(M, ['steel', 'groove'])])), lines.Height(up(tiles.ground()[0])); o = shapely.Polygon(json.loads((place.H / 'data/outline.json').read_text())['outline']); body = shapely.unary_union([g for g, *_ in place.feet().values()]); bad = []
for s in np.arange(0, o.length, .4):
    p = np.array(o.exterior.interpolate(s).coords[0]); q = np.array(o.exterior.interpolate((s + .1) % o.length).coords[0]); d = (q - p)/np.linalg.norm(q - p); n = np.array([d[1], -d[0]]); n = n if not o.contains(shapely.Point(p + n*.05)) else -n; a, b = ours([p - n*.08])[0], city([p + n*.08])[0]
    if not body.contains(shapely.Point(p)) and not (abs(a - b) <= .12): bad.append((*p.round(1), round(float(a), 2), round(float(b), 2)))
print('joint differs by more than 12 cm at', len(bad), 'of', int(o.length/.4)); import sys; "--all" in sys.argv and print(*bad, sep="\n")
