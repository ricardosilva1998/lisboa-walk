# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bodies of the houses for houses.js: heights (one place for them: BODY) and, for every storey block, the street line, the walls behind and the roof as triangles.
Writes data/shape.json. uv run -q --with numpy --with shapely python parts/saldanha/shape.py [-t]"""
import json, math, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Polygon
HERE = pathlib.Path(__file__).resolve().parent
# metres over the pavement (median along the street side), laser of data/sides.json: [set back from the street, top], a last [depth, rise, kind] is a sloping roof
BODY = {
    'monumental': [[0, 31], [4, 38], [8, 45.5]], 'atrium': [[0, 30], [4.2, 40.5]], 'fpm41': [[0, 66]], 'fpm41n': [[0, 56]], 'hotel': [[0, 32.3]], 'residence': [[0, 7.5]], 'residence_b': [[0, 33.3]], 'residence_t': [[0, 54]], 'residence_c': [[0, 30], [3, 33]],
    'fontes49': [[0, 21.4], [1.8, 23.8]], 'fontes47': [[0, 25.4]], 'fontes45': [[0, 25.2]], 'no11': [[0, 22.6], [1.6, 25.4]], 'no12': [[0, 10.6], [4.5, 2.4, 'slate']], 'no13': [[0, 12.2], [5, 2.4, 'tile']], 'no20': [[0, 18.4], [5, 2.2, 'metal']], 'no21': [[0, 28.6], [3, 32]],
    'rep2': [[0, 31.4], [3, 34]], 'rep4': [[0, 34.4]], 'rep6': [[0, 32.8], [3.5, 35.6]], 'rep8': [[0, 20], [1.7, 3.2, 'slate']], 'rep10': [[0, 20.6], [1.7, 3, 'slate']], 'rep13': [[0, 13], [5, 2.8, 'tile']], 'rep11': [[0, 16.6], [2, 2.4, 'slate']], 'rep9': [[0, 31.5], [5, 37.5]], 'rep5': [[0, 33.4], [4, 40]], 'rep3': [[0, 32.4], [3, 35]],
    'no28': [[0, 13.4], [5, 2.6, 'tile']], 'no31': [[0, 22.4], [5, 2.6, 'tile']], 'no32': [[0, 22.6], [5, 3, 'tile']]}
def outline(ring, paths): return Polygon(ring)
def main():
    plan = json.loads((HERE / 'data/plan.json').read_text())['own']; sides = json.loads((HERE / 'data/sides.json').read_text()); ring = {k: v['ring'] for k, v in plan.items()}; z = {}; out = {}
    # the tower of Fontes 41 and its lower wing; the slab of Fontes 42 and the tower at its end
    r = ring['fpm41']; ring['fpm41'] = r[:6]; ring['fpm41n'] = [r[5], *r[6:], r[0]]; b = Polygon(ring['residence_b']); (ax, ay), (bx, by) = ring['residence_b'][0], ring['residence_b'][5]; L = math.dist((ax, ay), (bx, by)); u = ((bx - ax) / L, (by - ay) / L); cut = lambda s, e: Polygon([(ax + u[0] * s + u[1] * w, ay + u[1] * s - u[0] * w) for s, w in ((s, -40), (e, -40), (e, 60), (s, 60))]); at = TOWER
    ring['residence_t'], ring['residence_b'] = [[list(p) for p in max(getattr(g, 'geoms', [g]), key=lambda q: q.area).exterior.coords[:-1]] for g in (b & cut(-30, at), b & cut(at, 200))]
    street = {k: [LineString(s['pts']) for s in v] for k, v in sides.items()}; street['fpm41n'] = street['fpm41']; street['residence_t'] = street['residence_b']; foot = {k: v[0]['z'] for k, v in sides.items()}; foot['fpm41n'] = foot['fpm41']; foot['residence_t'] = foot['residence_b']; long = {k: v[0]['len'] for k, v in sides.items()}; long['fpm41n'] = long['fpm41']; long['residence_t'] = long['residence_b']
    for name, body in BODY.items():
        P = shapely.geometry.polygon.orient(Polygon(ring[name]), 1); line = street[name][0]; base = float(np.median(foot[name])); lots = []
        for t in body:
            d = t[0]; q = P if d == 0 else P - line.buffer(d, cap_style='flat', join_style='mitre', mitre_limit=3); q = max(getattr(q, 'geoms', [q]), key=lambda g: g.area).simplify(.05); q = shapely.geometry.polygon.orient(q, 1); c = [tuple(p) for p in q.exterior.coords[:-1]]; n = len(c)
            on = [abs(line.distance(shapely.Point((c[i][0] + c[(i + 1) % n][0]) / 2, (c[i][1] + c[(i + 1) % n][1]) / 2)) - d) < .12 + .04 * d and math.dist(c[i], c[(i + 1) % n]) > .02 for i in range(n)]; paths, backs, i0 = [], [], next((i for i in range(n) if on[i] and not on[i - 1]), 0); run = None
            for k in range(n):
                i = (i0 + k) % n; a, e = c[i], c[(i + 1) % n]
                if on[i]: run = run or [a]; run.append(e)
                else:
                    if run: paths.append(run); run = None
                    backs.append([a, e])
            if run: paths.append(run)
            level = lambda p: float(np.interp(line.project(shapely.Point(p)), np.linspace(0, long[name], len(foot[name])), foot[name]))
            rows = []
            for p in paths:
                l = LineString(p); m = max(2, int(l.length / 2) + 1); rows.append(dict(pts=[[round(x, 3), round(y, 3)] for x, y in p], z=[round(level(l.interpolate(s)), 2) for s in np.linspace(0, l.length, m)]))
            tris = [[[round(x, 3), round(y, 3)] for x, y in g.exterior.coords[:3]] for g in shapely.constrained_delaunay_triangles(q).geoms]
            lots.append(dict(d=d, top=t[1], kind=t[2] if len(t) > 2 else 'flat', paths=rows, backs=[[[round(v, 3) for v in p] for p in e] for e in backs], tris=tris, m2=round(q.area)))
        out[name] = dict(base=round(base, 2), low=round(min(foot[name]) - 1.5, 2), lots=lots); print(name, round(base, 1), [(l['d'], l['top'], l['kind'], l['m2'], [round(LineString(p['pts']).length, 1) for p in l['paths']], len(l['backs'])) for l in lots])
    (HERE / 'data/shape.json').write_text(json.dumps(out))
def tower():      # where the high end of the slab in Fontes 42 stops
    d = np.load(HERE / 'cache/grid.npz')['s']; r = json.loads((HERE / 'data/plan.json').read_text())['own']['residence_b']['ring']; a, b = np.array(r[0]), np.array(r[5]); L = math.dist(a, b); u = (b - a) / L; n = np.array([u[1], -u[0]])
    for s in np.arange(0, L, 3): p = a + u * s + np.outer((4, 7, 10), n); print(round(s), [round(float(d[int(round(y - 1420)), int(round(x + 420))]) - 67.9) for x, y in p])
TOWER = 17.5
if __name__ == '__main__': tower() if '-t' in sys.argv else main()
