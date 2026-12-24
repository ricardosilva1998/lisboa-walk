# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""House fronts for the row tools (parts/chiado/rows.js, parts/avenida/modern.js): every outline edge of data/city.json that looks onto a street, with pavement and eave heights from the laser (cache/grid.npz, from measure.py). Writes data/houses.json.
uv run -q --with numpy --with shapely python parts/saldanha/fronts.py [-v]     then: node parts/chiado/rows.check.mjs parts/saldanha/data/houses.json"""
import collections, json, math, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; X0, Y0 = -420, 1420; OURS = lambda g: g.distance(Point(234, 2255)) <= 135      # piece 1: the square and the mouths of its streets. parts/santa_apolonia/fronts.py sets HERE, the corner of its grid, OURS and HAND
HAND = {'5000612010001': 'monumental', '4403305001001': 'atrium'}      # built by hand; the plain front is left out
PALE = ['e6dcc4', 'e9e2d2', 'dfd6c4', 'ece3cf', 'e2d3b4', 'e9d9b8', 'e3c478', 'e2b0a4']; MODERN = ['d9d5cc', 'cfcac0', 'e2dfd8', 'bfb8ab', 'd6cdbd']
def at(grid, p): p = np.atleast_2d(p); return grid[np.rint(p[:, 1] - Y0).astype(int), np.rint(p[:, 0] - X0).astype(int)]

def main():
    d = np.load(HERE / 'cache/grid.npz'); G, S = d['g'], d['s']; FACTS = json.loads((HERE / 'data/facts.json').read_text()) if (HERE / 'data/facts.json').exists() else {}      # what photos show, by house id
    city = json.loads((HERE / 'data/city.json').read_text()); parts = collections.defaultdict(list); address = {}
    for h in city['houses']:
        if 'Metro' in (h['address'] or ''): continue
        parts[h['id']].append(Polygon(h['ring']).buffer(0)); address[h['id']] = h['address'] or ''
    H = {k: shapely.union_all(v).buffer(.05).buffer(-.05) for k, v in parts.items()}; H = {k: max(getattr(g, 'geoms', [g]), key=lambda q: q.area) for k, g in H.items()}
    all_ = list(H.values()); every = shapely.STRtree(all_); lines = [LineString([p[:2] for p in l['line']]) for l in city['levels'] if len(l['line']) > 1]; roads = shapely.STRtree(lines); out = []
    for k, g in H.items():
        if k in HAND or g.area < 40 or not OURS(g): continue
        r = np.array(shapely.geometry.polygon.orient(g, 1).exterior.simplify(.12).coords[:-1]); runs = []      # counterclockwise: the street lies right of every edge, which runs left to right seen from there
        for a, b in zip(r, np.roll(r, -1, 0)):
            L = np.hypot(*(b - a)); t = (b - a) / max(L, 1e-9); n = np.array([t[1], -t[0]]); m = Point((a + b) / 2 + n * 1.2)
            free = L > .3 and not len(every.query(m, 'intersects'))
            if free:      # a street within 24 m, no house between
                road = lines[roads.nearest(m)]; q = road.interpolate(road.project(m)); free = m.distance(q) < 24 and np.dot([q.x - m.x, q.y - m.y], n) > 0 and not len(every.query(LineString([m, q]), 'intersects'))
            if not free: runs.append(None); continue
            if runs and runs[-1] and abs(runs[-1][2][0] * t[1] - runs[-1][2][1] * t[0]) < .08: runs[-1][1] = b
            else: runs.append([a, b, t])
        if len(runs) > 1 and runs[0] and runs[-1] and abs(runs[-1][2][0] * runs[0][2][1] - runs[-1][2][1] * runs[0][2][0]) < .08: runs[0][0] = runs.pop()[0]
        runs = [q for q in runs if q and np.hypot(*(q[1] - q[0])) > 2.2]
        if not runs: continue
        a, b, t = max(runs, key=lambda q: np.hypot(*(q[1] - q[0]))); n = np.array([t[1], -t[0]]); T = np.linspace(.12, .88, 12)[:, None]; prof = [float(np.median(at(S, a + (b - a) * T - n * o))) for o in (2, 3, 4, 6, 9)]
        eave = max(prof[0], min(prof[1], prof[0] + 1.5)); g0 = float(np.median(at(G, a + (b - a) * T + n * 2))); tall = eave - g0
        if tall < 5: continue
        flat = prof[3] - eave < 1.6; new = (flat and tall > 18) or tall > 26; rng = np.random.default_rng(int(k[-9:])); wide = float(np.hypot(*(b - a)))
        own = dict(plaster=str(rng.choice(MODERN)), style=['grid', 'piers', 'band', 'glass'][int(rng.integers(4))], roof='parapet') if new else dict(plaster=str(rng.choice(PALE)), pitch=round(float(rng.uniform(2.6, 3.3)), 2))
        if not new and prof[2] - eave > 1.4: own.update(roof='mansard', dorm=list(range(1, max(2, round(wide / own['pitch']) - 1), 2)))
        own.update(FACTS.get(k, {}))
        if '-v' in sys.argv: print(k, address[k], 'tall', round(tall, 1), 'roof', [round(p - eave, 1) for p in prof], 'new' if new else 'old', 'fronts', [round(float(np.hypot(*(q[1] - q[0]))), 1) for q in runs])
        for i, (a, b, t) in enumerate(runs):
            z = at(G, a + (b - a) * np.linspace(.02, .98, 9)[:, None] + np.array([t[1], -t[0]]) * 2); z = np.convolve(np.pad(z, 1, 'edge'), [.25, .5, .25], 'valid')
            out.append(dict(id=f'{k}_{i}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(float(v), 2) for v in z], top=round(eave, 1), base=round(g0 + .1, 2), upper=max(1, round((tall - 4.9) / 3.3)), name=address[k]) | own)
    for f in out:      # a right-angled corner of one house: no end wall there
        for h in out:
            if f is not h and f['id'].split('_')[0] == h['id'].split('_')[0] and math.dist(f['b'], h['a']) < .3:
                (a, b), (c, e) = ([(q['b'][i] - q['a'][i]) / math.dist(q['a'], q['b']) for i in (0, 1)] for q in (f, h))
                if a * e - b * c > .8: f.setdefault('corner', [False, False])[1] = True; h.setdefault('corner', [False, False])[0] = True
    assert out and all(math.dist(f['a'], f['b']) > 2 and f['top'] - min(f['z']) > 4 for f in out)
    (HERE / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, indent=0)); print(len(out), 'fronts of', len({f['id'].split('_')[0] for f in out}), 'houses,', sum('style' in f and bool(f['style']) for f in out), 'modern fronts; metres', round(sum(math.dist(f['a'], f['b']) for f in out)))
if __name__ == '__main__': main()
