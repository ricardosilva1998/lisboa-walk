# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The house fronts of Calcada da Estrela as a list for parts/chiado/rows.js: data/houses.json, from the map, the laser and our own floor.
sh: uv run -q --python 3.13 --with shapely --with numpy --with scipy --with rasterio --with pyproj python parts/estrela/houses.py      after ground.py. Check: node parts/chiado/rows.check.mjs parts/estrela/data/houses.json"""
import json, math, random, sys, pathlib; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import ground as G, numpy as np, shapely
from shapely import LineString, Point, Polygon
ROAD = LineString(G.CAL['road']); BENTO = shapely.make_valid(Polygon(json.loads((HERE.parent / 'sao_bento/place.json').read_text())['outline'])); BODY = G.BODY; S = np.load(HERE / 'cache/ground.npz')['s']
WALL = ['e9b9ae', 'e8c98a', 'f0e3bd', 'c98a72', 'e6d3a4', 'efe8d6', 'dfa58f', 'ecd9a8', 'f2ecd9']          # pink, ochre, brown-red, pale yellow (photos c446 to c459)
OWN = {'w476388068': dict(plaster='e6a99c', upper=3), 'w476388074': dict(plaster='f0e6cc')}          # lower corner house, pink with white strips (c454, c458)
def main():
    out = []; skipped = []
    for k, h in G.ROWS.items():
        lv = G.M['areas'][k]['tags'].get('building:levels'); own = random.Random(k); q = np.array(shapely.geometry.polygon.orient(h).exterior.coords); m = shapely.contains_xy(h.buffer(-1.2), G.GX, G.GY); s = S[m]; edges = []
        for a, b in zip(q, q[1:]):          # house on the left from a to b, so a is the left end seen from outside
            l = math.dist(a, b); t = (b - a) / (l or 1); n = np.array([t[1], -t[0]]); mid = (a + b) / 2
            if l < .4: continue
            free = sum(not BODY.buffer(-.05).contains(Point(*(a + (b - a) * f + n * 1.6))) and G.OUT.buffer(.1).contains(Point(*(a + (b - a) * f + n * 1.6))) for f in (.25, .5, .75)) >= (2 if k != 'w476388068' else 0) and not BODY.buffer(-.05).contains(Point(*(mid + n * 1.6))); edges.append([a, b, l, free and ROAD.distance(Point(mid)) < 24 and l > 1.6])
        # pieces of one straight front that the map cuts in two
        run = []
        for e in edges:
            if run and run[-1][3] and e[3] and np.dot(run[-1][1] - run[-1][0], e[1] - e[0]) / run[-1][2] / e[2] > .985: run[-1][1] = e[1]; run[-1][2] = math.dist(run[-1][0], run[-1][1])
            else: run.append(list(e))
        for i, e in enumerate(run): e.append(i)
        fr = [e for e in run if e[3]]
        if not fr: skipped.append(k); continue
        zs = [[round(float(z) + G.KERB, 2) for z in G.hat(*(e[0] + (e[1] - e[0]) * np.linspace(0, 1, 9)[:, None] + np.array([(e[1] - e[0])[1], -(e[1] - e[0])[0]]) / e[2] * .35).T)] for e in fr]; hi, lo = max(map(max, zs)), min(map(min, zs))
        roof = float(np.percentile(s, 55)) if len(s) else hi + 3.1 * float(lv or 3) + 1.5; top = roof - 1.3; n = max(1, round((top - (hi + lo) / 2) / 3.25))          # storeys by the laser, the map only fills in
        if top - hi < 3.4: top = hi + 3.1 * float(lv or 1) + .9; n = int(lv or 1)
        base = round(max((hi + lo) / 2, hi - 1.), 2); band = round(own.uniform(3.6, 4.1), 2); look = OWN.get(k, {}); upper = look.get('upper', max(0, round((top - base - band - .5) / 3.15)))
        if upper == 0: band = round(min(band, max(2.9, top - base - .7)), 2)
        for i, (e, z) in enumerate(zip(fr, zs)):
            prev = run[(e[4] - 1) % len(run)][3]; nxt = run[(e[4] + 1) % len(run)][3]
            out.append(dict(id=f'{k[1:]}_{i}', a=[round(c, 2) for c in e[0].tolist()], b=[round(c, 2) for c in e[1].tolist()], z=z, base=base, top=round(top, 2), band=band, upper=upper, plaster=look.get('plaster', own.choice(WALL)), corner=[bool(prev), bool(nxt)], wear=round(own.uniform(.2, .45), 2), age=own.choice(['streaks', 'fresh', 'streaks'])))
    (HERE / 'data/houses.json').write_text(json.dumps(out)); print(len(out), 'fronts of', len(G.ROWS), 'houses, none for', skipped, '| length', round(sum(math.dist(f['a'], f['b']) for f in out)), 'm | heights', sorted({(f['id'].split('_')[0][-3:], f['upper'], round(f['top'] - f['base'], 1)) for f in out}))
if __name__ == '__main__': main()
