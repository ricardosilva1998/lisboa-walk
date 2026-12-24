# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run --offline -q --with trimesh --with shapely --with numpy python parts/vehicles/buses.py : the bus lines in the walk, with the trams they meet -> parts/vehicles/traffic.json (same form as lines.json, which stays as it is)
Ways and stops: OpenStreetMap (route relations; 736 and 728 as in 2022). Each line is a closed round inside our area. A bus keeps to the right lane; where rails lie under that lane it drives on them, so that it stands in one queue with the trams."""
import heapq, json, math, sys
import numpy as np, shapely
from shapely import LineString, Point
sys.dont_write_bytecode = True; sys.path[:0] = ['parts/vehicles']
import lines as rails
from lines import L, N, P, REL, even, smooth, step
import osm
_, _, W, T, _, _ = osm.load()
# line: kind, metres between two buses, the round as places it passes, relations whose stops it serves
BUSES = {
    '736': ('b12', 1050, [(-653.8, -735.1), (-613, -787), (-578, -700), (-395.5, -640.1), (101.7, -513.4), (29, 40.6), (-119.1, 311.7), (-271.6, 772.5), (-419.7, 1563), (-549, 1561), (-297.5, 861.4), (-147.5, 288.7), (-27.2, 19.7), (-40.9, -375.2), (-45.7, -619), (-403.1, -640)], [19131145, 19131146]),
    '728': ('b18', 1250, [(-645.5, -711.8), (-613, -787), (-578, -700), (-395.5, -640.1), (59.6, -650.4), (877.3, -656), (1120, -598), (1180, -576), (1152, -538), (1092, -605), (59.6, -650.4), (-403.1, -640)], [9648577, 9648526]),
    '759': ('b12', 1250, [(-133.7, 239.8), (-27.3, -39.7), (-40.9, -375.2), (59.6, -650.4), (877.3, -656), (1120, -598), (1180, -576), (1152, -538), (1092, -605), (101.7, -513.4), (29, 40.6)], [3217592, 9471626])}
rails.BODY |= {'b12': [(3.3, -2.6, -2.7, 8.6)], 'b18': [(6.3, .4, -2.7, 7.6), (-1.2, -5.6, 0, 7.8)]}; rails.WIDE |= {'b12': 1.34, 'b18': 1.34}; rails.LONG |= {'b12': 12.5, 'b18': 18.5}      # sizes from run.js; real half width 1.275: more air and the two directions of Rua do Arsenal lock each other
DRIVE = 'motorway trunk primary secondary tertiary residential service unclassified living_street busway'.split(); DRIVE += [k + '_link' for k in DRIVE[:5]]
THIN = {'15_west': 1150, '15_east': 1150, '25': 900}      # with the buses these trams run further apart, or the bend at Corpo Santo, where nothing can pass, fills up
SKIP = ['Corpo Santo']      # lies in the narrow bend beside the trams: a bus standing there stops both directions of three lines
ROOM = 1.95      # middle of the bus from the right kerb

G, OF = {}, {}      # node -> [(node, metres)]; piece of street -> its way in the map
def edge(a, b, both, more=1., way=0): d = float(np.hypot(*np.subtract(P[a], P[b]))) * more; OF[a, b] = OF[b, a] = way; G.setdefault(a, []).append((b, d)); G.setdefault(b, []); both and G[b].append((a, d))
for i, t in T.items():
    if t.get('highway') in DRIVE and (t.get('access') not in ('no', 'private') or t.get('bus') == 'yes'):
        n = [q for q in W[i] if q in P]; one = t.get('oneway') == 'yes' or t.get('junction') == 'roundabout'; [edge(a, b, not one, 1.5 if t['highway'] == 'service' else 1., i) for a, b in zip(n, n[1:])]
ids = np.array(list(G)); xy = np.array([P[i] for i in ids]); near = lambda q: ids[np.hypot(*(xy - q).T).argmin()]
edge(near((1120, -598)), near((1180, -576)), True)      # 65 m of the river road missing in the map piece
def ways(places, mine):      # through all places and back to the first, never turning on the spot; `mine`: the ways the map gives for this line, everything else is a detour
    stops = [near(q) for q in places]; line, before = [stops[0]], None
    for goal in stops[1:] + stops[:1]:
        start = (line[-1], before); far = {start: 0.}; back = {}; heap = [(0., start)]
        while heap:
            d, s = heapq.heappop(heap)
            if s[0] == goal and s != start: break
            if d > far[s]: continue
            for b, l in G[s[0]]:
                l *= 1 if OF[s[0], b] in mine else 6
                if b != s[1] and d + l < far.get((b, s[0]), 1e18): far[b, s[0]] = d + l; back[b, s[0]] = s; heapq.heappush(heap, (d + l, (b, s[0])))
        else: raise SystemExit(f'no way to {P[goal]} from {P[line[-1]]}')
        part = []
        while s != start: part.append(s[0]); s = back[s]
        part = part[::-1]; before = ([line[-1]] + part)[-2]; line += part
    return np.array([P[i] for i in line], float)

mesh = np.load('far/cache/mesh.npz'); X = mesh['X'][:, :, :2]; ok = np.isin(mesh['K'], (0, 1, 2, 5)) & (X[:, :, 0].min(1) > -1200) & (X[:, :, 0].max(1) < 1400) & (X[:, :, 1].min(1) > -900) & (X[:, :, 1].max(1) < 1800)
ROAD = shapely.polygons(X[ok].astype(float)); TREE = shapely.STRtree(ROAD)
def road(q):      # which of these points lie on a roadway
    out = np.zeros(len(q), bool); out[TREE.query(shapely.points(q), predicate='intersects')[0]] = True; return out
def along(p, r=1): t = np.roll(p, -r, 0) - np.roll(p, r, 0); return t / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
def rolling(a, m, f): return f(np.stack([np.roll(a, k) for k in range(-m, m + 1)]), axis=0)
def around(p, sigma): return smooth(np.r_[p[-161:-1], p, p[1:161]], sigma)[160:-160]      # smooth() for a closed line
def bent(p, d=3): a, b, c = np.roll(p, 2 * d, 0), p, np.roll(p, -2 * d, 0); u, v = b - a, c - b; return np.hypot(*u.T) / np.maximum(np.abs(np.arctan2(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0], (u * v).sum(1))), 1e-9)

def eased(p):      # rounder where a bend is too sharp for a bus: 8 m
    p = even(np.r_[p, p[:1]]); want = np.zeros(len(p)); lev = (1.5, 3, 5, 7.5, 10, 13, 16, 20, 25); S = np.array([around(p, q) for q in lev]); k = np.arange(len(p))
    for _ in range(200):
        w = np.convolve(np.r_[want[-40:], want, want[:40]], np.ones(81) / 81, 'valid').clip(0, len(lev) - 1.001); f = w.astype(int); h = (w - f)[:, None]; q = S[f, k] * (1 - h) + S[f + 1, k] * h; q[-1] = q[0]; bad = np.flatnonzero(bent(q[:-1]) < 8)
        if not len(bad): return q
        m = np.zeros(len(p), bool); m[(bad[:, None] + np.arange(-40, 41)).ravel() % len(p)] = True; want = np.minimum(want + .15 * m, len(lev) - 1.01)
    print('STAYS TOO SHARP', end=' '); return q
def beside(g, kind):      # for every metre: how far, and which way back, the corners of the body stand off the roadway
    s = np.arange(0, g.length, 1.); push, deep = np.zeros((len(s), 2)), np.zeros(len(s)); at = lambda e: shapely.get_coordinates(shapely.line_interpolate_point(g, (s + e) % g.length))
    for a, b, i0, i1 in rails.BODY[kind]:
        A, B = at(a), at(b); u = (B - A) / np.hypot(*(B - A).T)[:, None]; m = np.c_[u[:, 1], -u[:, 0]]
        for i in (i0, (i0 + i1) / 2, i1):
            for j in (-1.25, 1.25):
                c = A + u * i + m * j; off = np.flatnonzero(~road(c))
                if not len(off): continue
                pt = shapely.points(c[off]); h, t = TREE.query_nearest(pt, all_matches=False); v = shapely.get_coordinates(shapely.shortest_line(pt[h], ROAD[t])).reshape(-1, 2, 2); v = v[:, 1] - v[:, 0]; d = np.hypot(*v.T); o = off[h]
                more = d > deep[o]; push[o[more]] = v[more]; deep[o] = np.maximum(deep[o], d)
    return push, deep

def outline():
    """place.json: the outline of place.trams.json (it has no area, it only says near what the page loads this place) with branches along the buses, the railway and the ferry's dock"""
    D = json.load(open('parts/vehicles/place.trams.json')); ring = D['outline']; L = json.load(open('parts/vehicles/traffic.json'))['lines']; R = json.load(open('parts/vehicles/rail.json'))['up']
    for path in [L[n]['points'] for n in ('736', '728', '759')] + [[q[:2] for q in R], [[-855, -824], [-985, -935]]]:
        way, left = [path[0]], 0.
        for a, b in zip(path, path[1:]):
            left += math.dist(a, b)
            if left > 100: way.append(b); left = 0.
        way = [[round(float(v), 1) for v in q] for q in way + [path[-1]]]; i, k = min(((i, k) for i in range(len(ring)) for k in range(len(way))), key=lambda q: math.dist(ring[q[0]], way[q[1]]))
        ring[i + 1:i + 1] = way[k:] + way[::-1] + way[:k + 1] + [ring[i]]      # out to both ends and back
    D |= dict(name='Trams, buses and ferries', files=['vehicles/tram_walk'] + ['vehicles/out/' + n for n in ('articulado', 'bus12', 'bus18', 'ferry')]); json.dump(D, open('parts/vehicles/place.json', 'w'), separators=(',', ':'), ensure_ascii=False); print(len(ring), 'points in the outline')
ASIDE = {'736': [(-446.9, 1396), (-448.9, 1400), (-451.9, 1406), (-455, 1412), (-457.3, 1418), (-458.2, 1424), (-458.8, 1430), (-459.6, 1437), (-459.6, 1442), (-458.5, 1446), (-455.8, 1450), (-453.2, 1453.5), (-450.9, 1457.5), (-448.3, 1462)]}      # the real side lane into the ring of Marquês de Pombal: the map's line lies 30 m on the lawn there (check/roads.mjs, MAP=)
def thin(q):
    keep = [0]
    for j in range(1, len(q) - 1):
        a, b = q[keep[-1]], q[j + 1]; v = q[keep[-1]:j + 2] - a; u = (b - a) / np.hypot(*(b - a))
        if np.abs(v[:, 0] * u[1] - v[:, 1] * u[0]).max() > .01 or (j - keep[-1]) * step > 10: keep.append(j)
    return [[round(float(v), 3) for v in q[j]] for j in keep + [len(q) - 1]]
def aside():
    """traffic.json: pieces of a line laid by hand (ASIDE)"""
    out = json.load(open('parts/vehicles/traffic.json'))['lines']
    for n, way in ASIDE.items():
        P_ = np.array(out[n]['points']); g = LineString(P_); at = lambda e: shapely.get_coordinates(shapely.line_interpolate_point(g, e)); a, b = (float(shapely.line_locate_point(g, Point(q))) for q in (way[0], way[-1])); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]
        q = even(np.r_[P_[s < a - 6], smooth(even(np.r_[at([a - 6, a - 3]), way, at([b + 3, b + 6])]), 2.), P_[s > b + 6]]); q[-1] = q[0]; h = LineString(q); more = h.length - g.length
        print(n, 'laid aside between %.0f and %.0f m, length %+.1f m, sharpest bend there %.1f m' % (a, b, more, bent(q[:-1])[int(a / step) - 20:int(b / step) + 20].min())); out[n].update(points=thin(q), stops=[[round(v + more * (v > b), 1), w] for v, w in out[n]['stops']]); print([v for v in out[n]['stops'] if a - 100 < v[0] < b + 100])
    json.dump(rails.meet(out), open('parts/vehicles/traffic.json', 'w'), separators=(',', ':'), ensure_ascii=False)
def room(want=1.42):
    """traffic.json: moves the lines away from kerbs and posts of the finished places, by what check/roads.mjs measured (cache/roads/out.json)"""
    out = json.load(open('parts/vehicles/traffic.json'))['lines']
    for n, rows in json.load(open('parts/vehicles/cache/roads/out.json'))['room'].items():
        g = LineString(out[n]['points']); q = even(np.array(out[n]['points'])); s = np.arange(len(q)) * g.length / (len(q) - 1); push = np.zeros(int(g.length) + 1)
        for at, right, left in rows: lack = (max(0, want - right) - max(0, want - left)); push[min(int(round(at)), len(push) - 1)] = lack if min(right, left) < want and right + left > 2 * want else (left - right) / 2 if right + left <= 2 * want else 0
        wide = np.where(rolling(push, 12, np.max) >= -rolling(push, 12, np.min), rolling(push, 12, np.max), rolling(push, 12, np.min)); wide = around(np.c_[wide, wide], 3.)[:, 0]      # 6 m: the array has a value for each metre, not half
        t = along(q[:-1], 4); q = q[:-1] + np.c_[-t[:, 1], t[:, 0]] * np.interp(s[:-1], np.arange(len(wide)), wide)[:, None]; q = np.r_[q, q[:1]]; far = LineString(q).length / g.length
        print(n, 'moved by at most %.2f m, over %d m; sharpest bend %.1f m; length %+.1f m' % (np.abs(wide).max(), (np.abs(wide) > .05).sum(), bent(q[:-1]).min(), LineString(q).length - g.length))
        out[n].update(points=thin(q), stops=[[round(a * far, 1), b] for a, b in out[n]['stops']])
    was = json.load(open('parts/vehicles/traffic.json')); out = rails.meet(out); print('pieces one behind the other', len(was['follow']), '->', len(out['follow']), '; meetings', len(was['shared']), '->', len(out['shared'])); json.dump(out, open('parts/vehicles/traffic.json', 'w'), separators=(',', ':'), ensure_ascii=False)
if __name__ == '__main__' and 'outline' in sys.argv: outline()
elif __name__ == '__main__' and 'room' in sys.argv: room()
elif __name__ == '__main__' and 'aside' in sys.argv: aside()
elif __name__ == '__main__' and 'meet' in sys.argv:      # only the meeting places again
    out = json.load(open('parts/vehicles/traffic.json'))['lines']; [out[n].update(apart=a) for n, a in THIN.items()]; out = rails.meet(out); json.dump(out, open('parts/vehicles/traffic.json', 'w'), separators=(',', ':'), ensure_ascii=False); [print(z) for z in out['shared'] if any('7' in q[0] for q in z) and sum(b - a for _, a, b in z) > 150]
elif __name__ == '__main__':
    old = json.load(open('parts/vehicles/lines.json')); out = old['lines']; names = list(BUSES); TRAMS = {n: np.array(v['points']) for n, v in out.items()}
    ALL = shapely.union_all([LineString(v) for v in TRAMS.values()]); on_rails = lambda p: shapely.distance(shapely.points(p), ALL) < .4
    for name, (kind, apart, places, rels) in BUSES.items():
        raw = even(np.r_[w := ways(places, {m['ref'] for rel in rels for m in REL[rel]['members'] if m['type'] == 'way'}), w[:1]]); base = around(raw, 3.)[:-1]; t = along(base, 4); n = np.c_[t[:, 1], -t[:, 0]]; d = np.arange(0, 14, .25)
        reach = []
        for side in (1, -1):      # metres to the kerb on the right and on the left
            q = (base[:, None] + side * n[:, None] * d[None, :, None]).reshape(-1, 2); on = road(q).reshape(len(base), -1); on[:, :4] = True; reach.append(np.where(on.all(1), d[-1], d[on.argmin(1)]))
        right, left = (rolling(r, 28, np.min) for r in reach); wide = right + left; off = np.where(wide < 4.6, (right - left) / 2, np.maximum(right - ROOM, (right - left) / 2)); off = np.convolve(np.r_[off[-60:], off, off[:60]], (k := np.exp(-(np.arange(-60, 61) / 20.) ** 2 / 2)) / k.sum(), 'valid')
        p = base + n * off[:, None]
        for own in TRAMS.values():      # onto the rails where they lie under this lane and run our way
            g = LineString(own); s = shapely.line_locate_point(g, shapely.points(p)); on = shapely.get_coordinates(shapely.line_interpolate_point(g, s)); a = shapely.get_coordinates(shapely.line_interpolate_point(g, np.minimum(s + .5, g.length))) - on; far = np.hypot(*(on - p).T)
            is_ = (far < 1.3) & ((a * t).sum(1) > .48); is_ = rolling(rolling(is_, 12, np.max), 12, np.min) & (far < 1.9); is_ = rolling(rolling(is_, 40, np.min), 40, np.max); w_ = np.convolve(np.r_[(f := is_.astype(float))[-24:], f, f[:24]], np.ones(49) / 49, 'valid'); w_ = np.where(is_, np.clip(2 * w_ - 1, 0, 1), 0)[:, None]; p = p + (on - p) * w_
        q = eased(p); best = (1e18, q)
        for _ in range(24):      # where a corner of the body leaves the roadway, the line goes the other way: a bus swings out before a tight turn
            g = LineString(q); push, deep = beside(g, kind)
            best = min(best, (float(np.maximum(deep - .2, 0).sum()), q), key=lambda b: b[0])
            if deep.max() < .25: break
            push[on_rails(shapely.get_coordinates(shapely.line_interpolate_point(g, np.arange(len(push), dtype=float))))] = 0; s = np.arange(len(q)) * g.length / (len(q) - 1); f = np.stack([np.interp(s, np.arange(len(push)), push[:, c], period=len(push)) for c in (0, 1)], 1); q = eased((q + around(f, 3.) * 2.2)[:-1])
        q = best[1]; r = bent(q[:-1]); g = LineString(q); print(name, round(g.length), 'm, sharpest bend %.1f m at' % r.min(), q[r.argmin()].round(), end='; '); push, deep = beside(g, kind); miss = deep > .25
        cut = np.flatnonzero(np.diff(np.r_[0, miss.astype(int), 0])); print('beside the roadway %.1f %%:' % (100 * miss.mean()), [(int(a), int(b), round(float(deep[a:b].max()), 1), q[int(a / step)].round().tolist()) for a, b in zip(cut[::2], cut[1::2])])
        stops = {}
        half = max(e for e in (6., 9.) if (e == 9.) == (kind == 'b18'))
        for way, rel in enumerate(rels):      # the first relation is the way there, the second the way back
            for m in REL[rel]['members']:
                if m['type'] != 'node' or not m['role'].startswith('stop') or m['ref'] not in P: continue
                d = np.hypot(*(q - P[m['ref']]).T); d[len(q) // 2:] += 0 if way else 99; d[:len(q) // 2] += 99 if way else 0; e = int(d.argmin())
                if d[e] < 16: stops[float(round((e * step - half + 1) % g.length, 1))] = N[m['ref']].get('tags', {}).get('name', '')      # the nose stands at the sign
        stops = sorted(v for v in stops.items() if v[1] not in SKIP); stops = [v for i, v in enumerate(stops) if not i or v[0] - stops[i - 1][0] > 40 + 160 * (v[1] == stops[i - 1][1])]
        if stops[-1][1] == stops[0][1] and stops[0][0] + g.length - stops[-1][0] < 200: stops.pop(0 if stops[0][0] < half + 1 else -1)      # the same stop on both sides of the seam
        keep = [0]
        for j in range(1, len(q) - 1):
            a, b = q[keep[-1]], q[j + 1]; v = q[keep[-1]:j + 2] - a; u = (b - a) / np.hypot(*(b - a))
            if np.abs(v[:, 0] * u[1] - v[:, 1] * u[0]).max() > .01 or (j - keep[-1]) * step > 10: keep.append(j)
        keep.append(len(q) - 1); out[name] = dict(front=names.index(name), rear=names.index(name), kind=kind, apart=apart, next=name, points=[[round(float(v), 3) for v in q[j]] for j in keep], stops=stops); print('   stops:', stops)
    [out[n].update(apart=a) for n, a in THIN.items()]; out = rails.meet(out); print(len(out['follow']), 'pieces one behind the other;', len(out['shared']), 'meetings'); [print('  ', z) for z in out['shared'] if sum(b - a for _, a, b in z) > 200]
    json.dump(out, open('parts/vehicles/traffic.json', 'w'), separators=(',', ':'), ensure_ascii=False)
