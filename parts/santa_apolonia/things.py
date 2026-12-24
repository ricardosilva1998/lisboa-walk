# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees, street lamps, white road lines -> data/trees_placed.json (models: parts/cebolas/trees_*.glb, copied by near.js), things.glb, data/things.json (posts).
Tree places from the city's list (data/city.json), heights and spread from the laser; lamps: grey masts with two arms along the avenue (photos 154, 162, 687), about every 34 m, places by eye.   Run like floors.py, after it and blocks.py."""
import json, math
import numpy as np, shapely
from shapely import LineString, Point, Polygon
from floors import ME, OUT, ROOT, STATION, height, world
import roads
from blocks import BUST
from measure import G, S, at
from kit import Front, Model, beam, write
KINDS = dict(pine0=(5.4, 7.2), pine1=(4.9, 6.2), pine2=(5.9, 7.6), broad0=(13, 9), broad1=(11, 8.5), young0=(5.2, 3.2))      # as parts/cebolas/place_trees.py
C = json.loads((ME / 'data/city.json').read_text()); HOUSES = shapely.union_all([Polygon(h['ring']).buffer(0) for h in C['houses'] if h['top'] - h['ground'] > 2 and h['id'] != '3600903001001'] + [world(STATION)]); MUSEUM = Polygon(next(h['ring'] for h in C['houses'] if h['id'] == '3600903001001')).buffer(0)
R = np.random.default_rng(8); posts = []
def trees():
    out, no = [], 0
    for i, (x, y, kind) in enumerate(C['trees']):
        p = Point(x, y)
        if not OUT.buffer(-.8).contains(p) or HOUSES.distance(p) < 1.2 or MUSEUM.contains(p): continue
        f = height(x, y)
        if not f or f[1] in ('asphalt', 'ballast'): no += 1; continue
        d = np.array([(a, b) for a in range(-3, 4) for b in range(-3, 4) if a * a + b * b < 10]); h = float(np.nanpercentile(at(S, x + d[:, 0], y + d[:, 1]) - at(G, x + d[:, 0], y + d[:, 1]), 85))
        h = 4.2 if not h > 3 else min(h, 17); k = f'pine{i % 3}' if kind.startswith('Pinus') else 'young0' if h < 5.5 else f'broad{i % 2}'; H, W = KINDS[k]; high = h / H; w = .55 if 'italica' in kind else 1.; out.append(dict(kind=k, x=x, y=y, z=round(f[0], 2), turn=round(float(R.uniform(0, 6.28)), 2), high=round(high, 3), wide=round(high * w * float(R.uniform(.88, 1.12)), 3)))
    (ME / 'data/trees_placed.json').write_text(json.dumps(out).replace('}, ', '},\n')); print(len(out), 'trees,', no, 'left out on the road'); return out
def lines(m, streets):
    def strip(a, b, w):
        d = (b - a) / np.hypot(*(b - a)); o = np.array((-d[1], d[0])) * w / 2; c = (a - o, b - o, b + o, a + o); z = [height(*p) for p in c]
        return [(*p, q[0] + .008) for p, q in zip(c, z)] if all(q and q[1] == 'asphalt' for q in z) else None
    n = 0
    for s in streets:
        t = s['tags']; l = LineString(s['line']); k = int(t.get('lanes') or 0)
        if t.get('highway') in ('primary', 'tertiary') and k > 1:
            for j in range(1, k):
                for v in np.arange(2, l.length - 3, 8):
                    a, b = (np.array(l.interpolate(e).coords[0]) for e in (v, v + 3)); d = (b - a) / 3; o = np.array((-d[1], d[0])) * (j - k / 2) * 3.2; q = strip(a + o, b + o, .14)
                    if q: m.quad('plain', *q, (.62, .62, .60)); n += 1
        if t.get('footway') == 'crossing' and t.get('crossing') != 'unmarked':      # stripes run with the traffic, across the footpath
            run = []
            for v in np.arange(.5, l.length - .5, 1.):
                a, b = (np.array(l.interpolate(e).coords[0]) for e in (v - .25, v + .25)); d = (b - a) / .5; o = np.array((-d[1], d[0])) * 1.6; c = (a + b) / 2; q = strip(c - o, c + o, .5); q and run.append(q)
            if len(run) > 3: [m.quad('plain', *q, (.62, .62, .60)) for q in run]
    for l, w, dashed in roads.lines():
        for v in np.arange(1, l.length - 1, 8 if dashed else 2):
            a, b = (np.array(l.interpolate(min(e, l.length)).coords[0]) for e in (v, v + (3 if dashed else 2))); q = np.hypot(*(b - a)) > .2 and strip(a, b, w)
            if q: m.quad('plain', *q, (.62, .62, .60)); n += 1
    print(n, 'dashes')
def door(m):
    """Closed gate in the museum's west arch (photo 230 shows it dark): two leaves of dark wood 0.5 m behind its front; the arch itself is a deep niche in parts/museu_militar."""
    a, b = roads.W(24.65 - 1.12, 3.), roads.W(24.65 + 1.12, 3.); f = Front(m, a, b); c = (.045, .05, .042); f.box('plain', 0, f.L, -6.8, -2.3, -.08, 0, c)
    for x in (.12, 1.2): f.box('plain', x, x + .92, -6.45, -5.5, 0, .04, tuple(1.5 * v for v in c)); f.box('plain', x, x + .92, -5.35, -3.6, 0, .04, tuple(1.5 * v for v in c))
def entrance(m):
    """ENTRADA on the empty gold plate over the museum's east door (parts/museu_militar/museum.py: corners B and C, middle T, plate 35 cm behind the front)."""
    f = Front(m, (1269.53, -484.99), (1240.12, -437.28)); w, high, gap = .11, .19, .055; I = dict(E=[[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .5), (.8, .5)]], N=[[(0, 0), (0, 1), (1, 0), (1, 1)]], T=[[(0, 1), (1, 1)], [(.5, 0), (.5, 1)]], R=[[(0, 0), (0, 1), (.75, 1), (1, .87), (1, .63), (.75, .5), (0, .5)], [(.5, .5), (1, 0)]], A=[[(0, 0), (.5, 1), (1, 0)], [(.2, .35), (.8, .35)]], D=[[(0, 0), (0, 1), (.6, 1), (1, .7), (1, .3), (.6, 0), (0, 0)]])
    for k, c in enumerate('ENTRADA'):
        y = 26.87 + (k - 3) * (w + gap) - w / 2; g = shapely.union_all([LineString([(y + a * w, -2.115 + b * high) for a, b in l]).buffer(.012, cap_style='square', join_style='mitre', mitre_limit=2) for l in I[c]]); [f.face('plain', q, -.345, (.03, .03, .03)) for q in getattr(g, 'geoms', [g])]
def lamps(m, streets, T):
    L = shapely.line_merge(shapely.union_all([LineString(s['line']) for s in streets if s['tags'].get('name') == 'Avenida Infante Dom Henrique'])); placed = []; g = (.30, .32, .34)
    for l in sorted(getattr(L, 'geoms', [L]), key=lambda q: -q.length):
        for v in np.arange(10, l.length, 34):
            a, b = (np.array(l.interpolate(min(e, l.length)).coords[0]) for e in (v, v + 1)); d = (b - a) / max(np.hypot(*(b - a)), 1e-6)
            for side in (-1, 1):
                o = np.array((-d[1], d[0])) * side; c = next((a + o * r for r in np.arange(4, 13, .5) if (f := height(*(a + o * r))) and f[1] in ('calcada', 'slab') and (e := height(*(a + o * (r + .6)))) and e[1] != 'asphalt'), None)
                if c is None or not OUT.contains(Point(*c)) or HOUSES.distance(Point(*c)) < 1.5 or any(math.dist(c, q) < 24 for q in placed) or any(math.hypot(c[0] - t['x'], c[1] - t['y']) < 2 for t in T): continue
                placed.append(c); z = height(*c)[0]; posts.append([round(float(c[0]), 2), round(float(c[1]), 2), .16, round(z - .2, 2), round(z + 9, 2)]); beam(m, 'plain', (*c, z - .1), (*c, z + 1.2), .13, g, 8); beam(m, 'plain', (*c, z + 1.2), (*c, z + 11), .08, g, 8)
                for w in (-1, 1): e = c + o * w * 1.7; beam(m, 'plain', (*c, z + 10.7), (*e, z + 11.1), .045, g, 5); h = [e - o * w * .1 - d * .16, e + o * w * .75 - d * .16, e + o * w * .75 + d * .16, e - o * w * .1 + d * .16]; m.prism('plain', [tuple(q) for q in h], z + 11.05, z + 11.17, g, bottom=True)
    print(len(placed), 'lamps')
def gallery(m, a=(1115.3, -709.7), b=(1230., -635.), w=4.):
    """White steel gallery on the quay: goes on where walkway() of parts/terreiro_do_trigo/marks.py ends, same shape. Closed end, the deck is not for walking."""
    c = (.75, .77, .78); f = Front(m, a, b); f.a = f.a - f.o * w / 2; f.box('white', 0, f.L, -1.75, -1.45, 0, w, c); f.box('white', -.1, f.L + .1, 2.2, 2.42, -.25, w + .25, c); f.box('white', f.L - .08, f.L, -1.45, -.4, 0, w, c)
    for y in np.arange(4.5, f.L, 9.):
        for o in (.12, w - .12): p = f.at(y, 0, o)[:2]; z = (height(*p) or (-7.1,))[0]; beam(m, 'white', (*p, z - .2), (*p, 2.2), .11, c, 6); posts.append([round(float(p[0]), 2), round(float(p[1]), 2), .2, round(z - .5, 2), 2])
    for o in (.06, w - .06): [beam(m, 'white', f.at(0, z, o), f.at(f.L, z, o), .03, c, 5) for z in (-.4, -.75, -1.1)]
def masts():
    """Feet of the masts of the overhead wires in parts/props/station_lines.glb (only the page draws them) -> posts to stop at."""
    b = (ROOT / 'parts/props/station_lines.glb').read_bytes(); n = int.from_bytes(b[12:16], 'little'); j = json.loads(b[20:20 + n]); node = next(q for q in j['nodes'] if q['name'] == 'wires'); a = j['accessors'][j['meshes'][node['mesh']]['primitives'][0]['attributes']['POSITION']]; v = j['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126
    V = np.stack([np.frombuffer(b, '<f4', 3, 28 + n + v.get('byteOffset', 0) + a.get('byteOffset', 0) + k * v.get('byteStride', 12)) for k in range(a['count'])]); feet = []
    for x, z, y in V[V[:, 1] < -6.3]:
        if all(math.hypot(x - q[0], -y - q[1]) > 1 for q in feet): feet.append((x, -y))
    low = V[V[:, 1] < -6.3]; feet = [low[np.hypot(low[:, 0] - x, -low[:, 2] - y) < 1][:, (0, 2)].mean(0) * (1, -1) for x, y in feet]; assert 5 <= len(feet) <= 20, len(feet); print(len(feet), 'masts'); return [[round(float(x), 2), round(float(y), 2), .16, -6.6, 1.5] for x, y in feet]
if __name__ == '__main__':
    streets = [s for s in json.loads((ROOT / 'far/cache/plan-east.json').read_text())['streets'] if LineString(s['line']).intersects(OUT)]; T = trees(); a, b, g = Model(), Model(), Model(); gallery(g); lines(a, streets); lamps(b, streets, T); door(g); entrance(g); posts += [[round(1221.7 + 26.5 * k / 8, 2), round(-519.7 + 17.3 * k / 8, 2), .68, -7.2, 6] for k in range(9)]; posts += masts() + [[*BUST, .95, round(height(*BUST)[0], 2), round(height(*BUST)[0] + 2.94, 2)]]      # columns of the museum's porch
    write(ME / 'things.glb', {'lines': a, 'lamps': b, 'gallery': g}, prefix='things_'); (ME / 'data/things.json').write_text(json.dumps(dict(posts=posts)))
    print(a.count(), b.count(), g.count(), 'triangles')
