# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tram overhead lines of the zones that ordered them -> parts/props/tram_<zone>.glb (one node `tram`, vertex colours, project coordinates).
  uv run -q --with numpy --with pillow --with shapely --with rasterio --with pyproj python parts/props/tram_lines.py [zone ...]
Wires from parts/trees_lamps/wires.py; tracks from each zone's own map data; heights from the laser ground (tools/height.py); a cross wire
ends on a house wall where the city plan has one within 13 m, else on a green post. tram_<zone>_posts.json: [x, y, z, radius] of the posts."""
import importlib.util, json, math, pathlib, struct, sys
import numpy as np, shapely, shapely.ops
from shapely.geometry import LineString, Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
def load(name, path): s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
H = load('station_hall', HERE / 'station_hall.py'); W = load('wires', ROOT / 'parts/trees_lamps/wires.py'); height = load('height', ROOT / 'tools/height.py').height
J = lambda p: json.loads((ROOT / p).read_text())
tram = lambda ways, key: [w[key] for w in ways if w['tags'].get('railway') == 'tram']
# zone: (tracks, contact wire height, post style: None plain, 'tall' 8 m, 'lantern' 8 m with a hanging lantern)
ZONES = dict(
    bairro_alto=(lambda: tram(J('parts/bairro_alto/data/map.json')['ways'].values(), 'p'), 5.6, None),
    belem_palace=(lambda: list(J('parts/belem_palace/data/rails.json').values()), 5.6, 'tall'),
    estrela=(lambda: [J('parts/estrela/data/map.json')['lines'][str(i)]['xy'] for i in (183449016, 183449027, 149309275, 460588083)], 5.7, None),
    sao_carlos=(lambda: tram(J('parts/sao_carlos/cache/map.json')['ways'], 'line'), 5.6, 'lantern'),
)

def houses(zone, box):
    """Walls to hook on: the city plan, plus the zone's own house outlines and fronts (the middle of town is not in the plan)."""
    rings = [h['outline'] for n in ('west', 'north', 'east') for h in J(f'far/cache/plan-{n}.json')['houses']]
    for f in (f'parts/{zone}/data/map.json', f'parts/{zone}/cache/map.json', f'parts/{zone}/data/houses.json'):
        if not (ROOT / f).exists(): continue
        d = J(f); items = d if isinstance(d, list) else d.get('houses', [])
        items = list(items.values() if isinstance(items, dict) else items)
        if isinstance(d, dict):
            for key in ('ways', 'lines', 'areas', 'rels'):
                v = d.get(key, {}); items += [w for w in (v.values() if isinstance(v, dict) else v) if 'building' in (w.get('tags') or {})]
            items += [{'rings': h[-1]} for h in d.get('city-houses', []) if isinstance(h, list) and isinstance(h[-1], list)]
        for h in items:
            if not isinstance(h, dict): continue
            if 'a' in h and 'b' in h: rings.append([h['a'], h['b']])
            for k in ('outline', 'p', 'line', 'xy', 'pts', 'ring'):
                if isinstance(h.get(k), list): rings.append(h[k])
            rings += h.get('rings', [])
    out = []
    for r in rings:
        c = np.array([p[:2] for p in r if isinstance(p, list) and isinstance(p[0], (int, float))], float)
        if len(c) > 1 and (c.max(0) > box[0]).all() and (c.min(0) < box[1]).all(): out.append(LineString(c))
    return shapely.STRtree(out), out

def pieces(zone):
    """The tracks inside the zone's outline, a point every metre."""
    area = Polygon(J(f'parts/{zone}/place.json')['outline']).buffer(6); out = []
    for t in ZONES[zone][0]():
        for l in shapely.get_parts(LineString(np.array(t, float)[:, :2]).intersection(area)):
            if l.geom_type == 'LineString' and l.length > 4: out.append(np.array(shapely.segmentize(l, 1.).coords))
    return sorted(out, key=len, reverse=True)

def straight(line, a, b, off=.38):
    """Does the track between distances a and b stay near the straight wire?"""
    p, q = np.array(line.interpolate(a).coords[0]), np.array(line.interpolate(b).coords[0]); d = q - p; n = np.linalg.norm(d)
    if n < .05: return True
    m = np.array([line.interpolate(s).coords[0] for s in np.arange(a, b, 1.)]) - p
    return np.abs(d[0] * m[:, 1] - d[1] * m[:, 0]).max() / n <= off

def spans(tracks, tree, walls):
    """Cross wires: at most 28 m apart on every track, closer in bends; each one carries all tracks it passes."""
    lines = [LineString(t) for t in tracks]; out = []
    def cross(line, s):
        p = np.array(line.interpolate(s).coords[0]); d = np.array(line.interpolate(min(s + 1, line.length)).coords[0]) - np.array(line.interpolate(max(s - 1, 0)).coords[0]); n = np.array((-d[1], d[0])) / np.linalg.norm(d)
        ray = LineString([p - n * 7, p + n * 7]); near = [0.]      # offsets of the tracks beside this one
        for l in lines:
            x = ray.intersection(l)
            for q in ([x] if x.geom_type == 'Point' else getattr(x, 'geoms', [])):
                if q.geom_type == 'Point': near.append(float((np.array(q.coords[0]) - p) @ n))
        ends = []
        for side, edge in ((-1, min(near)), (1, max(near))):
            a = p + n * edge; r = LineString([a, a + n * side * 13]); hits = [shapely.distance(Point(a), r.intersection(walls[i])) for i in tree.query(r, predicate='intersects')]
            ends.append((*(a + n * side * min(hits)), 'wall') if hits and min(hits) > .6 else (*(a + n * side * 3.3), 'mast'))
        return ends
    def held(line):
        out_ = []
        for a, b in out:
            x = LineString([a[:2], b[:2]]).intersection(line)
            if x.geom_type == 'Point': out_.append(line.project(x))
        return out_
    for line in lines:
        L = line.length; cur = 0.; first = True
        while cur < L - .6:
            have = [s for s in held(line) if cur + .5 < s <= min(cur + 28, L) and straight(line, cur, s)]
            if have and max(have) > cur + (0 if first else 9): cur = max(have); first = False; continue
            s = .5 if first and not have else min(cur + 28, L - .5)
            while s > cur + 1.5 and not straight(line, cur, s): s -= 1
            out.append(cross(line, s)); cur = s; first = False
    return out

# São Carlos, 24 December: hooks on map walls outside their outline, where the real roofs lie 1 to 6 m lower. Posts on their footway instead:
# (hook x, y) -> (post x, y, ground z from the zone's floor field; the laser lies on the low roofs there)
SAO_CARLOS_POSTS = {(-234.00, -578.21): (-234.15, -578.05, 12.80), (-224.11, -572.21): (-224.05, -571.75, 10.68), (-223.71, -571.48): (-224.05, -571.75, 10.68),
                    (-219.25, -564.13): (-219.45, -564.00, 10.01), (-240.58, -599.14): (-242.95, -599.15, 13.97)}

# the hook 3 m above its 11 m roof, behind Município's parapet: no wire there (the post at the other end stays, the zone's own spot)
SAO_CARLOS_NO_WIRE = (-240.09, -594.20)

def mend(zone, S):
    """What the zones asked after placing the lines: posts off the road, their own post spots, no wire ending in the air."""
    S = [[tuple(e) for e in s] for s in S]
    if zone == 'sao_carlos':
        spots = J('parts/sao_carlos/data/order_spots.json')['posts']      # [x, y, z, old x, old y]
        fronts = {h['id']: LineString([h['a'], h['b']]) for h in J('parts/sao_carlos/data/houses.json')}
        def moved(was, k, to, kind):
            """The new end; the wire keeps its old straight way over the tracks and bends 1.5 m beyond them to reach it."""
            a, far = np.array(was[k][:2]), np.array(was[1 - k][:2]); u = (a - far) / np.linalg.norm(a - far); via = a - u * 1.8; d = np.array(to) - far
            bend = d @ u > np.linalg.norm(via - far) and abs(u[0] * d[1] - u[1] * d[0]) > .3
            return (float(to[0]), float(to[1]), kind, *([tuple(via)] if bend else []))
        for s in S:
            was = list(s)
            for k, (x, y, kind) in enumerate(was):
                if kind == 'wall' and math.hypot(x + 200.4, y + 554.6) < 1.5: s[k] = (x, y, 'mast'); continue      # a mapped corner the zone has not built
                if kind != 'mast': continue
                for front, near in (('96319704_1', (-120.7, -503.1)), ('97030535_5', (-120.1, -493.3))):      # outside the outline: hook on the house
                    if math.hypot(x - near[0], y - near[1]) < 1: q = fronts[front].interpolate(fronts[front].project(Point(x, y))); s[k] = moved(was, k, (q.x, q.y), 'wall')
                for new in spots:
                    if math.hypot(x - new[3], y - new[4]) < .3 and math.hypot(x - new[0], y - new[1]) > .05: s[k] = moved(was, k, new[:2], 'mast')
        left = dict(SAO_CARLOS_POSTS)
        for s in S:
            was = list(s)
            for k, (x, y, kind, *_) in enumerate(was):
                hook = next((h for h in left if kind == 'wall' and math.dist(h, (x, y)) < .2), None)
                if hook: s[k] = moved(was, k, left.pop(hook)[:2], 'mast')
        assert not left, f'no wire hooks here any more: {list(left)}'
    return S

def asphalt(zone, kind='asphalt'):
    """The carriageway as the zone's floor has it."""
    b = (ROOT / f'parts/{zone}/floor.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; G = json.loads(b[20:20 + n]); data = b[28 + n:]
    def acc(i):
        a = G['accessors'][i]; view = G['bufferViews'][a['bufferView']]; kind = {5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]
        assert view.get('byteStride', 0) in (0, k * np.dtype(kind).itemsize)
        return np.frombuffer(data, kind, a['count'] * k, view.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    T = [acc(p['attributes']['POSITION'])[acc(p['indices']).ravel().astype(int)].reshape(-1, 3, 3) for m in G['meshes'] for p in m['primitives'] if kind in G['materials'][p['material']]['name']]
    xy = np.concatenate(T)[:, :, [0, 2]] * (1, -1); polys = shapely.polygons(xy.astype(float)); out = shapely.union_all(polys[shapely.area(polys) > 1e-3]).buffer(.02); shapely.prepare(out); return out

def settle(zone, S):
    """After the review of 23 December: a wire hooks only on a front that is there and high enough; Belém's and Bairro Alto's posts stand clear of
    every tram way (Belém: 0.35 m behind the kerb); no doubled wires. São Carlos keeps the zone's own post spots."""
    area = Polygon(J(f'parts/{zone}/place.json')['outline'])
    walls = [(LineString([h['a'], h['b']]), h['top']) for h in J(f'parts/{zone}/data/houses.json')]
    if (ROOT / f'parts/{zone}/data/solid.json').exists():
        d = J(f'parts/{zone}/data/solid.json'); walls += [(LineString([w[:2], w[2:4]]), w[5]) for w in (d['walls'] if isinstance(d, dict) else d) if math.dist(w[:2], w[2:4]) > .05]
    tree = shapely.STRtree([w for w, _ in walls]); near = lambda q, r: [walls[i] for i in tree.query(q.buffer(r)) if walls[i][0].distance(q) < r]
    ways = shapely.union_all([LineString(np.array(t, float)[:, :2]) for t in ZONES[zone][0]()]); road = shapely.union_all([asphalt(zone, k) for k in ('asphalt', 'sett')]).buffer(0) if zone == 'belem_palace' else None      # its setts are road too
    if road is not None: shapely.prepare(road)
    z = height(*np.array([e[:2] for s in S for e in s], float).T)[0].reshape(-1, 2)
    held = lambda q, need: not area.contains(q) or any(top >= need for _, top in near(q, .35))
    def outer(s, k):
        """The rail farthest toward end k, and the way out from there."""
        a, b = np.array(s[1 - k][:2]), np.array(s[k][:2]); u = (b - a) / np.linalg.norm(b - a); x = LineString([a, b + u * .5]).intersection(ways)
        t = [float((np.array(q.coords[0]) - a) @ u) for q in getattr(x, 'geoms', [x]) if q.geom_type == 'Point' and not q.is_empty]
        return (a + u * max(t) if t else b - u * 2.), u
    def mast(start, u):
        for r in np.arange(0, 9, .2):
            q = Point(start + u * r)
            if any(w.crosses(LineString([start, start + u * max(r, .01)])) for w, _ in near(q, r + .5)): return None      # a house is in the way
            if ways.distance(q) < 2. or near(q, .3) or (road is not None and road.distance(q) < .35): continue
            return (float(q.x), float(q.y), 'mast')
    def beside(p):      # the wire runs along the kerb there: the nearest free spot round the old one
        for r in np.arange(.5, 5, .25):
            for a in np.arange(24) * math.tau / 24:
                q = Point(p[0] + r * math.cos(a), p[1] + r * math.sin(a))
                if ways.distance(q) >= 2. and not near(q, .3) and (road is None or road.distance(q) >= .35): return (float(q.x), float(q.y), 'mast')
    out, posts, dropped, armed = [], [], 0, 0
    for i, s in enumerate(S):
        s = list(s); bad = [k for k, e in enumerate(s) if e[2] == 'wall' and not held(Point(e[:2]), z[i, k] + W.FIX + .3)]
        for k, e in enumerate(S[i]):
            if zone == 'sao_carlos' or not (e[2] == 'mast' or (k in bad and zone == 'belem_palace')): continue
            at, u = outer(S[i], k); found = mast(at + u * 1.6, u) if zone == 'belem_palace' else mast(np.array(e[:2], float), u)
            found = found or beside(e[:2])
            if found: s[k] = found; bad = [j for j in bad if j != k]
            elif k not in bad: bad.append(k)
        if bad:      # nothing to hold this end: an arm from the post at the other end, or no wire at all
            k = bad[0]
            if len(bad) > 1 or s[1 - k][2] != 'mast': dropped += 1; continue
            at, u = outer(s, k); tip = at + u * .45; s = [s[1 - k], (float(tip[0]), float(tip[1]), 'tip')]; armed += 1
        if zone != 'sao_carlos':
            s = [(*next((q for q in posts if math.dist(q, e[:2]) < 2.), e[:2]), *e[2:]) if e[2] == 'mast' else e for e in s]
            if any(min(math.dist(s[0][:2], a[:2]) + math.dist(s[1][:2], b[:2]), math.dist(s[0][:2], b[:2]) + math.dist(s[1][:2], a[:2])) < 4. for a, b in out): continue
            posts += [e[:2] for e in s if e[2] == 'mast' and e[:2] not in posts]
            assert all(ways.distance(Point(e[:2])) >= 1.9 for e in s if e[2] == 'mast'), s
        out.append(tuple(s))
    print(f'  {zone}: {dropped} wires dropped, {armed} turned into arms'); return out

def estrela(tracks, tree, walls):
    """As the zone ordered: posts only on the spots of data/posts_ok.json, on the loop one post with a bracket arm about every 16 m on the
    outer side, no cross wire over 25 m; where nothing fits, none (the contact wire then hangs free, at most 40 m)."""
    ok = shapely.union_all([q for r in J('parts/estrela/data/posts_ok.json') for q in shapely.get_parts(shapely.make_valid(Polygon(r[0], r[1:]))) if q.area > .05]); shapely.prepare(ok)
    turning = lambda t: np.abs(np.diff(np.unwrap(np.arctan2(*np.diff(t, axis=0).T[::-1])))).sum()
    lines = [LineString(t) for t in tracks]; loop = max(range(len(tracks)), key=lambda i: turning(tracks[i])); middle = tracks[loop].mean(0); out = []
    def solve(k, s):
        line = lines[k]; p = np.array(line.interpolate(s).coords[0]); d = np.array(line.interpolate(min(s + 1, line.length)).coords[0]) - np.array(line.interpolate(max(s - 1, 0)).coords[0]); n = np.array((-d[1], d[0])) / np.linalg.norm(d)
        ray = LineString([p - n * 4.5, p + n * 4.5]); near = [0.]
        for l in lines:
            x = ray.intersection(l); near += [float((np.array(q.coords[0]) - p) @ n) for q in getattr(x, 'geoms', [x]) if q.geom_type == 'Point' and not q.is_empty]
        edge = {-1: min(near), 1: max(near)}
        def wall(side):
            a = p + n * edge[side]; r = LineString([a, a + n * side * 13]); hits = [shapely.distance(Point(a), r.intersection(walls[i])) for i in tree.query(r, predicate='intersects')]
            return (*(a + n * side * min(hits)), 'wall') if hits and min(hits) > .6 else None
        def spot(side, far):
            return next(((float(q[0]), float(q[1]), 'mast') for r in np.arange(1.2, far, .25) for q in [p + n * (edge[side] + side * r)] if ok.contains(Point(q))), None)
        W_ = {side: wall(side) for side in (-1, 1)}; fits = lambda a, b: a and b and math.dist(a[:2], b[:2]) <= 25
        if k != loop and fits(W_[-1], W_[1]): return (W_[-1], W_[1])
        sides = [1 if (p - middle) @ n > 0 else -1] if k == loop else [1, -1]
        arms = [(q, side) for side in sides for q in [spot(side, 6.5)] if q]
        if arms:      # one post, its arm reaching over the track(s)
            q, side = min(arms, key=lambda a: math.dist(a[0][:2], p)); tip = p + n * (edge[-side] - side * .45)
            return (q, (float(tip[0]), float(tip[1]), 'tip'))
        if k != loop:
            a, b = (W_[side] or spot(side, 16) for side in (-1, 1))
            if fits(a, b): return (a, b)
    def held(line):
        xs = [LineString([a[:2], b[:2]]).intersection(line) for a, b in out]
        return [line.project(q) for x in xs for q in getattr(x, 'geoms', [x]) if q.geom_type == 'Point' and not q.is_empty]
    for k in sorted(range(len(lines)), key=lambda i: -lines[i].length):
        L = lines[k].length; cur = -15.5
        while cur < L - 8:
            have = [s for s in held(lines[k]) if cur + 8 < s <= cur + 24]
            if have: cur = max(have); continue
            for ds in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 8):
                s = min(max(cur + 16 + ds, .5), L - .5); found = solve(k, s)
                if found: out.append(found); break
            else: s = cur + 16
            cur = max(s, cur + 6)
    assert all(ok.contains(Point(e[:2])) for q in out for e in q if e[2] == 'mast') and all(math.dist(a[:2], b[:2]) <= 25 for a, b in out)
    for i, line in enumerate(lines):      # no more than 40 m of wire past the last support, at either end
        h = held(line); a, b = max(min(h) - 40, 0), min(max(h) + 40, line.length)
        if a > .5 or b < line.length - .5: tracks[i] = np.array(shapely.segmentize(shapely.ops.substring(line, a, b), 1.).coords); lines[i] = LineString(tracks[i])
    for i, line in enumerate(lines):
        at = sorted([0, *held(line), line.length]); print(f'  estrela track {i}: longest free contact wire {max(np.diff(at)):.0f} m of {line.length:.0f}' + (' (loop)' if i == loop else ''))
    return out

def build(zone):
    _, W.HIGH, post = ZONES[zone]; tracks = pieces(zone); v = np.concatenate(tracks); tree, walls = houses(zone, (v.min(0) - 20, v.max(0) + 20))
    S = estrela(tracks, tree, walls) if zone == 'estrela' else settle(zone, mend(zone, spans(tracks, tree, walls))) if zone in ('belem_palace', 'bairro_alto', 'sao_carlos') else mend(zone, spans(tracks, tree, walls))
    z = lambda p: height(*np.asarray(p, float).T)[0]
    t3 = [np.c_[t, np.convolve(np.pad(z(t), 3, 'edge'), np.ones(7) / 7, 'valid')] for t in tracks]
    ez = z([e[:2] for s in S for e in s]); assert np.isfinite(ez).all() and all(np.isfinite(t).all() for t in t3), 'a point has no laser height'
    if zone == 'belem_palace':      # posts stand on the zone's own floor
        floor = load('belem_floors', ROOT / 'parts/belem_palace/floors.py').height
        for i, e in enumerate([e for s in S for e in s]):
            if e[2] == 'mast' and (at := floor(e[0], e[1], ez[i] + 1.)): ez[i] = at[0]
    if zone == 'sao_carlos':
        for i, e in enumerate([e for s in S for e in s]):
            ez[i] = next((g for x, y, g in SAO_CARLOS_POSTS.values() if e[2] == 'mast' and math.dist((x, y), e[:2]) < .05), ez[i])
    S3 = [tuple((e[0], e[1], float(ez[2 * i + k]), *e[2:]) for k, e in enumerate(s)) for i, s in enumerate(S)]
    shapes = []
    bare = [s for s in S3 if zone == 'sao_carlos' and any(e[3] == 'wall' and math.dist(e[:2], SAO_CARLOS_NO_WIRE) < .2 for e in s)]
    assert len(bare) == (zone == 'sao_carlos'), bare
    hung = [s for s in S3 if s not in bare]
    for _, V, F, col in W.overhead(t3, hung, free=True) + [p for p in W.overhead([], bare) if p[0] in ('mast', 'cap')]: shapes.append(H.flat(H.quads([[tuple(V[i]) for i in f] for f in F]), col))
    for s in S3:      # bracket arms
        if s[1][3] != 'tip': continue
        a, b = (np.array((e[0], e[1], s[0][2] + W.FIX)) for e in s); d = (b - a) / np.linalg.norm(b - a)
        shapes += [H.tube([a, b], .03, W.GREEN, 4), H.tube([a - (0, 0, .7), a + d * 1.2], .018, W.GREEN, 3)]
    stood = set()
    for s in S3:
        for k, (x, y, g, kind, *_) in enumerate(s):
            if kind != 'mast' or (round(x), round(y)) in stood: continue
            stood.add((round(x), round(y)))
            if not post: continue
            green = W.GREEN; shapes += [H.cyl(x, y, g + W.FIX + .4, g + 7.9, .06, green, 8, .045), H.cyl(x, y, g + 7.9, g + 8.05, .08, green, 8, .02), H.cyl(x, y, g - .4, g + .9, .14, green, 8, .11)]
            if post == 'lantern':
                d = np.array(s[1 - k][:2]) - (x, y); d /= np.linalg.norm(d); a = np.array((x, y)) + d * .7
                shapes += [H.tube([(x, y, g + 5.25), (*a, g + 5.25)], .022, green, 4), H.tube([(*a, g + 5.25), (*a, g + 5.1)], .01, green, 3),
                           H.cyl(*a, g + 4.68, g + 5.0, .11, (.45, .40, .26), 6, .17), H.cyl(*a, g + 5.0, g + 5.12, .2, green, 6, .03)]
    if zone == 'bairro_alto':      # house cables across the street, above the tram's wire, slack
        for i, (p, q) in enumerate(S3):
            if i % 2 or p[3] != 'wall' or q[3] != 'wall': continue
            a, b = (np.array((e[0], e[1], e[2] + 7.6 + .5 * (i % 3))) for e in (p, q)); b[2] += .4
            shapes.append(H.tube([a + (b - a) * t - (0, 0, 1.4 * t * (1 - t)) for t in np.linspace(0, 1, 7)], .011, W.BLACK, 3))
    T = np.concatenate([s[0] for s in shapes]); C = np.concatenate([s[1] for s in shapes]); g = H.G.Glb()
    g.mesh('tram', T, C, g.material('kit_tram_line', .55, metal=.4))
    assert S and g.drawn <= 60000, (len(S), g.drawn)
    g.save(HERE / f'tram_{zone}.glb'); masts = len(stood)
    feet = {e[:2]: e[2] for s in S3 for e in s if e[3] == 'mast'}
    (HERE / f'tram_{zone}_posts.json').write_text(json.dumps([[round(float(x), 2), round(float(y), 2), round(float(g_), 2), .14] for (x, y), g_ in feet.items()]))      # [x, y, z, radius], to bump into
    print(zone, f'track {sum(LineString(t).length for t in tracks):.0f} m, {len(hung)} cross wires, {masts} posts, {sum(e[3] == 'wall' for q in hung for e in q)} wall hooks, {g.drawn} triangles')

def bollards():
    """São Carlos street bollards: thin black post with a small ball, one instanced draw on the zone's spots."""
    at = np.array(J('parts/sao_carlos/data/order_spots.json')['bollards'], float); g = H.G.Glb(); iron = (.012, .014, .015)
    ball = [H.cyl(0, 0, .82 + a, .82 + b, math.sqrt(.055**2 - a * a), iron, 8, math.sqrt(.055**2 - b * b)) for a, b in ((-.05, -.025), (-.025, .012), (.012, .042))]
    shapes = [H.cyl(0, 0, -.05, .1, .062, iron, 8, .045), H.cyl(0, 0, .1, .75, .04, iron, 8, .034), H.cyl(0, 0, .75, .78, .05, iron, 8, .03), *ball]
    g.mesh('bollard', np.concatenate([s[0] for s in shapes]), np.concatenate([s[1] for s in shapes]), g.material('kit_iron', .5, metal=.4), at=np.c_[at, np.zeros(len(at))])
    g.save(HERE / 'bollards_sao_carlos.glb'); print(len(at), 'bollards', g.drawn, 'triangles')

if __name__ == '__main__':
    for zone in sys.argv[1:] or ZONES: build(zone)
    if not sys.argv[1:] or 'sao_carlos' in sys.argv: bollards()
