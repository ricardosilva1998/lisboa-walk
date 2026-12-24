# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Writes parts/quay/waysout.json and parts/quay_east/waysout.json for tools/waysout.mjs: the map has no street over our edges, so every 20 m straight over the edge (1 m inside, before the bollards, to 3 m outside). After a new outline: python3 parts/quay/ways.py"""
import json, math, pathlib
R = pathlib.Path(__file__).resolve().parents[1]
# the edge one can walk over: first and last corner, metres to the first way (12: past the station's free-standing wall, x 165.6 to 170.9; 2.5: the corner itself is the dock's water) (not: Comércio's wall at x 106; the river side, which begins at x 230 along the ferry station)
EDGE = dict(quay=[('ferry station', (120, -920), (222, -920), 12), ('land', (357.9, -871.4), (689.58, -898.45), 2.5)], quay_east=[('land', (688.73, -895.57), (1695.78, -348.53), 10)])
REST = (365.37, -873.22), (343.05, -858.99), (358.38, -835.88), (380.04, -850.85)   # Cebolas' restaurant stands across the dock's corner (parts/cebolas/data/solid.json): no way starts or ends in it
in_rest = lambda x, y: len({(b[0] - a[0]) * (y - a[1]) > (b[1] - a[1]) * (x - a[0]) for a, b in zip(REST, REST[1:] + REST[:1])}) == 1
assert in_rest(363, -853) and not in_rest(382, -844)
for n, parts in EDGE.items():
    o = [tuple(p) for p in json.loads((R / n / 'place.json').read_text())['outline']]; area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1])); out = []
    for what, a, b, left in parts:
        line = o[o.index(a) : o.index(b) + 1]; assert len(line) > 1, (n, what)
        for p, q in zip(line, line[1:]):
            l = math.dist(p, q); u = ((q[1] - p[1]) / l, (p[0] - q[0]) / l); u = u if area > 0 else (-u[0], -u[1]); s = left
            while s < l:
                x, y = (p[i] + (q[i] - p[i]) * s / l for i in (0, 1)); out.append(dict(name=f'{what} {x:.0f},{y:.0f}', path=[[round(x + u[0] * d, 2), round(y + u[1] * d, 2)] for d in (-1, 0, 3)])); in_rest(x, y) and out.pop(); s += 20
            left = s - l
    (R / n / 'waysout.json').write_text('[\n' + ',\n'.join('  ' + json.dumps(w, ensure_ascii=False) for w in out) + '\n]\n'); print(n, len(out))
