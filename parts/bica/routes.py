# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ways a visitor takes through Bica -> cache/routes.json.   $U parts/bica/routes.py, then
python3 tools/slot.py --pics node parts/lift/walkway.mjs --places bica --routes parts/bica/cache/routes.json"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H)]
import numpy as np, shapely
import paving as P, place
def at(s, u): return [round(float(v), 2) for v in P.pt(s, u)[0][:2]]
W = [(shapely.LineString([w[:2], w[2:4]])) for w in json.loads((H / 'data/walls.json').read_text())]
def free(s, u):          # as far to the side as the houses leave room; round the car that stands at s 17
    while abs(u) > .3 and min(l.distance(shapely.Point(at(s, u))) for l in W) < .55: u -= .1*np.sign(u)
    return at(s, u)
def side(k): return [free(s, k*(float(P.bed(s)) + .75)) for s in range(4, 205, 4)]
out = [at(205, -.2), at(216, -.2), at(226, -.4), at(231.9, -.8), at(233, -2.1), at(240, -2.1), at(250, -2.1), at(float(P.gate(-2.1)) - 1, -.9), at(float(P.gate(-.9)) + 2.5, -.9)]
R = {'left pavement': side(1), 'right pavement': side(-1), 'middle of the street': [at(s, 1.3 if 10 < s < 24 else 0) for s in range(4, 205, 4)], 'ramp, stairs, door': out, **{'lane ' + k: [list(q) for q in v] for k, v in place.LANES.items() if k != 'square'}, 'yard': [at(200, -1.1), at(209, -1.1), at(211, -4), at(217, -7), at(226, -8), at(226, -4), at(226.5, -11.5)], 'yard, south': [at(200, 1.1), at(209, 1.1), at(211, 2.6), at(217, 3), at(226, 2.6)]}
R = {n: w for k, v in R.items() for n, w in ((k + ', down' if not k.startswith('lane') else k, v), (k + ', back', v[::-1]))}
eye, to = P.pt(60, 0, 1.7)[0], P.pt(90, 0, 1.7)[0]
def seen(i, out=3., back=5.):            # a front from the lane before it, looking along it
    f = F[i]; a, b = f['a'], f['b']; n = ((b[0] - a[0])**2 + (b[1] - a[1])**2)**.5; t = ((b[0] - a[0])/n, (b[1] - a[1])/n); o = (t[1], -t[0])
    return ','.join(f'{v:.2f}' for v in (a[0] - back*t[0] + out*o[0], a[1] - back*t[1] + out*o[1], a[0] + .6*n*t[0], a[1] + .6*n*t[1], 3))
F = {f['id']: f for f in json.loads((H / 'data/houses.json').read_text())}
(H / 'cache/routes.json').write_text(json.dumps(dict(look=';'.join(seen(i) for i in ('w271452808_0', 'w271452808_2', 'w1378976037_1', 'r1396073_2')), place='bica', fast=['back', 'pavement', 'middle', 'lane'], start=dict(pos=[*map(float, eye)], look=[*map(float, to)], mm=24), routes=R))); print(len(R), 'routes')
