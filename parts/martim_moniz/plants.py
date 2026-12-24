# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where trees and shrubs stand: map trees, and crowns the laser sees on the lawns and streets -> data/plants.json [kind, shape, x, y, z, height, turn].
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/martim_moniz/plants.py [picture]"""
import json, math, pathlib, sys
import numpy as np, shapely
from scipy import ndimage as nd
from shapely import Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import study, place
osm = json.loads((HERE / 'data/osm.json').read_text()); O = Polygon(json.loads((HERE / 'place.json').read_text())['drawn']).buffer(-1.5); g, t = study.scan('ground'), study.scan('top'); rnd = np.random.default_rng(8)
houses = shapely.union_all([Polygon(w['p']).buffer(1.2) for w in osm['ways'] if 'building' in w['tags'] and len(w['p']) > 3] + [Polygon([(352, 160), (374, 160), (374, 186), (352, 186)])]); shapely.prepare(houses)      # and the containers of 2024
h = nd.gaussian_filter(np.clip(t - g, 0, 25), 1.6); peak = (h == nd.maximum_filter(h, size=9)) & (h > 1.6); out = []
kind = lambda n: 'palm' in json.dumps(n['tags'])
def add(x, y, top, k):
    if not O.contains(Point(x, y)) or houses.contains(Point(x, y)) or any(math.hypot(x - o[2], y - o[3]) < 3.2 for o in out): return
    out.append([k, len(out) % 3, round(float(x), 2), round(float(y), 2), round(float(study.at(g, x, y)), 2), round(float(np.clip(top, 3.2, 14)), 1), int(rnd.integers(360))])
BEDS = [(a, b) for a in (33.2, 43.2, 48.2, 58.2, 63.2, 73.2, 78.2, 88.2, 93.2, 103.2, 108.2) for b in (-15.2, -5.2, 10.3, 20.3)] + [(a, b) for a in (-7, -2.3, 2.3, 7, 11.7) for b in (-16., 21.3)]; bed = np.array([place.world(*b) for b in BEDS])
for n in osm['nodes']:      # the map calls the plants in the beds trees too; photo 140 shows knee-high shrubs
    if n['tags'].get('natural') == 'tree':
        x, y = n['p']; i, j = int((y - study.Y0)/study.STEP), int((x - study.X0)/study.STEP)
        if 0 <= i - 4 and 0 <= j - 4 and i + 5 < h.shape[0] and j + 5 < h.shape[1] and np.hypot(*(bed - (x, y)).T).min() > 3: add(x, y, h[i-4:i+5, j-4:j+5].max()*1.25, 'date_palm' if kind(n) else 'nettle')
m = len(out); s, v = place.local(np.c_[study.X0 + np.where(peak)[1]*study.STEP, study.Y0 + np.where(peak)[0]*study.STEP]).T
for k in np.argsort(-h[peak]):
    x, y = study.X0 + np.where(peak)[1][k]*study.STEP, study.Y0 + np.where(peak)[0][k]*study.STEP; r = math.hypot(s[k] - 146.5, v[k] - 2.6); floor_ = -10 < s[k] < 125 and -18.5 < v[k] < 23.8 or r < 24 or math.hypot(s[k] + 6, v[k] - 2.7) < 20
    if not floor_ and -40 < s[k] < 178 and -40 < v[k] < 45 or 350 < x < 375 and 92 < y < 128: add(x, y, h[peak][k]*1.25, 'nettle')
# the green belt: the laser flew in winter and sees half of it; photos 136, 138, 141 and 239 show crowns that touch, with shrubs below
belt = [Polygon(w['p']).buffer(-.7) for w in osm['ways'] if 440540200 <= w['id'] <= 440540216]
for b in belt:
    s_, v_ = place.local(np.array(b.centroid.coords[0])); long = abs(v_ - 2.6) > 18; x0, y0, x1, y1 = b.bounds; tries = np.c_[rnd.uniform(x0, x1, 2500), rnd.uniform(y0, y1, 2500)]
    for x, y in tries[shapely.contains_xy(b, tries[:, 0], tries[:, 1])]:
        i, j = int((y - study.Y0)/study.STEP), int((x - study.X0)/study.STEP); seen = float(h[max(0, i-4):i+5, max(0, j-4):j+5].max())
        if seen < (.5 if long else 2.) or any(o[0] == 'nettle' and math.hypot(x - o[2], y - o[3]) < 3.9 for o in out): continue
        out.append(['nettle', len(out) % 3, round(float(x), 2), round(float(y), 2), round(float(study.at(g, x, y)), 2), round(float(np.clip(max(seen*1.25, rnd.uniform(4.2, 6.6)), 3.5, 13)), 1), int(rnd.integers(360)), 1.3])
bush = []
for b in belt:
    s_, v_ = place.local(np.array(b.centroid.coords[0]))
    if abs(v_ - 2.6) < 18: continue
    x0, y0, x1, y1 = b.bounds; tries = np.c_[rnd.uniform(x0, x1, 900), rnd.uniform(y0, y1, 900)]
    for x, y in tries[shapely.contains_xy(b, tries[:, 0], tries[:, 1])]:
        if abs(place.local(np.array([x, y]))[1] - 2.6) < 23.5 or any(math.hypot(x - o[2], y - o[3]) < 2.3 for o in bush) or any(math.hypot(x - o[2], y - o[3]) < .7 for o in out): continue
        bush.append(['shrub', len(bush) % 3, round(float(x), 2), round(float(y), 2), round(float(study.at(g, x, y)) - .05, 2), round(float(rnd.uniform(1., 2.1)), 2), int(rnd.integers(360)), round(float(rnd.uniform(1.2, 1.6)), 2)])
out = [o if len(o) > 7 or o[0] != 'nettle' else [*o, 1.2] for o in out]
n = len(out)
for a, b in BEDS[-10:]: x, y = place.world(a, b); out.append(['nettle', len(out) % 3, round(float(x), 2), round(float(y), 2), round(float(place.floor(a)) - .04, 2), round(float(rnd.uniform(3.6, 5.0)), 2), int(rnd.integers(360))])      # small trees round the jets (photo 239)
n = len(out)
for a, b in BEDS[:-10]:
    x, y = place.world(a, b); out.append(['bed', len(out) % 3, round(float(x), 2), round(float(y), 2), round(float(place.floor(a)) - .04, 2), round(float(rnd.uniform(.8, 1.1)), 2), int(rnd.integers(4))*90])
out += bush
# no two alike and no closed hedge (138, 239, 283): low trees that branch near the ground, some taller ones between them, gaps, a few pale hanging ones by the channel
mix, wood, r2 = [], [], np.random.default_rng(12)
for o in out:
    if o[0] != 'nettle': mix.append(o); continue
    s_, v_ = place.local(np.array(o[2:4])); belt_ = abs(v_ - 2.6) > 15 or s_ < 6
    if belt_ and o[5] < 7 and r2.random() < (.36 if s_ < 8 else .20): continue
    h_ = o[5]*r2.uniform(.78, 1.25)*(1.45 if belt_ and r2.random() < .10 else 1); k_ = 'pale' if 6 < s_ < 34 and abs(v_ - 2.6) > 15 and r2.random() < .38 else 'park' if h_ < 6.8 or r2.random() < .35 else 'nettle'
    mix.append([k_, 0 if k_ == 'pale' else int(r2.integers(3)), *o[2:5], round(float(np.clip(h_, 2.8, 13)), 2), o[6], round(float(r2.uniform(.85, 1.25)), 2)]); wood.append(mix[-1])
out = wood + [o for o in mix if o[0] not in ('nettle', 'park', 'pale')]; n = len(wood)
r3 = np.random.default_rng(31)
GV = np.load(HERE / 'cache/ground.npz')['V']      # the drawn ground: on the steep bank it lies above the laser's
def shrub(x, y, h_, wide):
    q = (abs(GV[:, 0] - x) < 1.2) & (abs(GV[:, 1] - y) < 1.2); z_ = float(np.median(GV[q, 2])) if q.any() else float(study.at(g, x, y))
    out.append(['shrub', len(out) % 3, round(float(x), 2), round(float(y), 2), round(z_ - .08, 2), round(float(h_), 2), int(r3.integers(360)), round(float(wide), 2)])
for w in osm['ways']:      # ragged bushes, no two alike (15, 283)
    if 440540200 <= w['id'] <= 440540216:
        p = Polygon(w['p']).buffer(-.6); x0, y0, x1, y1 = p.bounds if not p.is_empty else (0, 0, 0, 0)
        for _ in range(int(p.area/70)):
            x, y = r3.uniform(x0, x1), r3.uniform(y0, y1)
            if p.contains(Point(x, y)): shrub(x, y, r3.uniform(.4, 1.3), r3.uniform(.7, 1.6))
CLIFF = shapely.LineString([(384.9, 58), (378.8, 42.4), (382.5, 38.5), (385.6, 37.6)])
for _ in range(230):      # ivy and bushes on the old wall behind Salao Lisboa (15)
    x, y = r3.uniform(370, 392), r3.uniform(44, 72)
    if not houses.contains(Point(x, y)) and CLIFF.distance(Point(x, y)) > 1.4: shrub(x, y, r3.uniform(1.6, 3.4), r3.uniform(1.2, 2.))
x, y, z_, h_, _ = place.STREET_TREE; out.insert(0, ['nettle', 1, x, y, z_, h_, 40, 1.25]); n += 1
for o in out:
    if math.hypot(o[2] - 398.5, o[3] - 196.5) < .1: o[5] = 2.9      # kept low: from the pool it hid the mall's name
(HERE / 'data/plants.json').write_text(json.dumps(out)); H = [o[5] for o in out[:n]]; print(m, 'map trees,', n, 'trees stand,', len(out) - n, 'beds and shrubs; heights', np.percentile(H, [0, 25, 50, 75, 100]))
if 'picture' in sys.argv:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(12, 11)); ax.imshow(np.clip(t - g, 0, 14), origin='lower', extent=(study.X0, study.X1, study.Y0, study.Y1), cmap='viridis'); ax.plot([o[2] for o in out[:m]], [o[3] for o in out[:m]], 'r.', ms=9); ax.plot([o[2] for o in out[m:n]], [o[3] for o in out[m:n]], 'wx'); ax.plot([o[2] for o in out[n:]], [o[3] for o in out[n:]], 'm.', ms=4); ax.set_xlim(200, 480); ax.set_ylim(10, 270); fig.tight_layout(); fig.savefig(HERE / 'cache/plants.png', dpi=80)
