# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""House bodies of parts/chiado/rows.js that come out behind their own house: 11 m deep unless the front says "deep". Idea and first version: Martim Moniz, parts/martim_moniz/cache/poke.py (23 December 2026).
uv run -q --with numpy --with "shapely>=2.1" python parts/holes/deep.py [place ...]      (without a place: every place with data/houses.json; --test)
Tells bodies that stand on a mapped way (first, m of the way inside the body) or more than 8 m2 outside every house of the maps, and bodies that run through a lower house of the same list and stand out above its roof (found by Martim Moniz at w157075773). shortcut: reads data/houses.json only; what a near.js changes afterwards is not seen, run tools/holes.py for that."""
import json, pathlib, subprocess, sys
import numpy as np, shapely
from shapely import LineString, Polygon
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent; sys.path.insert(0, str(ROOT / 'far'))

def bodies(fronts):      # as rows.js cuts them: at corners, and short of the front on the other street
    js = "import { prepare } from './parts/chiado/rows.js'; let s = ''; for await (const c of process.stdin) s += c; const all = JSON.parse(s); console.log(JSON.stringify(prepare(all).map(f => [f.id, f.a, f.b, f.cut, f.deep ?? null])))"
    r = subprocess.run(['node', '--input-type=module', '-e', js], input=json.dumps(fronts), capture_output=True, text=True, cwd=ROOT)
    if r.returncode: raise RuntimeError(r.stderr[-600:])
    for i, a, b, (ca, cb, D), deep in json.loads(r.stdout):
        a, b = np.array(a[:2], float), np.array(b[:2], float); L = np.hypot(*(b - a)); u = (b - a) / L; n = np.array([-u[1], u[0]]); w = np.clip([ca * D, cb * D], 0, L / 2)
        yield i, deep, D, Polygon([a, b, b + n * D - u * w[1], a + n * D + u * w[0]]).buffer(0)

def judge(body, houses, ways):      # (m of a way inside the body, m2 outside all houses, where)
    core = body.buffer(-.8); on = [(name, core.intersection(l)) for name, l in ways if core.intersects(l)]; out = body.difference(houses).buffer(-.3).buffer(.3); name, best = max(on, key=lambda q: q[1].length, default=('', None))
    spot = (best if best is not None else out).representative_point() if best is not None or not out.is_empty else body.centroid; return round(best.length, 1) if best is not None else 0., round(out.area, 1), name, (round(spot.x, 1), round(spot.y, 1))

def through(all_, fronts, known, tree):      # bodies that stand over 1.5 m higher than another house of the list and over 4 m2 inside it: [(m2, m higher, id, id of the lower one, where)]
    own, tops = {}, {f['id']: f['top'] for f in fronts}      # own: the house of the maps behind each front, the one that holds a spot half a metre behind its middle
    for f in fronts:
        a, b = np.array(f['a'][:2], float), np.array(f['b'][:2], float); u = (b - a) / np.hypot(*(b - a)); q = shapely.Point((a + b) / 2 + np.array([-u[1], u[0]]) * .5); own[f['id']] = next((int(k) for k in tree.query(q) if known[k].contains(q)), None)
    high = {}
    for i, k in own.items():
        if k is not None: high[k] = max(high.get(k, (-99, '')), (tops[i], i))
    out = []
    for i, _, _, b in all_:
        for k in tree.query(b):
            if k == own[i] or own[i] is None or int(k) not in high or tops[i] - high[int(k)][0] < 1.5: continue
            q = b.intersection(known[k].difference(known[own[i]])).buffer(-.3)
            if q.area > 4: r = q.representative_point(); out.append((round(q.area, 1), round(tops[i] - high[int(k)][0], 1), i, high[int(k)][1], (round(r.x, 1), round(r.y, 1))))
    return sorted(out, reverse=True)

def test():
    house, lane = Polygon([(0, 0), (10, 0), (10, 5), (0, 5)]).buffer(.3), [('lane', LineString([(-20, 8), (20, 8)]))]; body = lambda deep: next(iter(bodies([dict(id='h', a=[10, 0], b=[0, 0], z=[0, 0, 0, 0, 0], top=9, floors=[], shops=[], **({'deep': deep} if deep else {}))])))
    # a -> b with the house on the left: here a is the right end, so the body goes to -y; mirror the lane for it
    flip = lambda g: shapely.transform(g, lambda p: p * [1, -1]); i, deep, D, b = body(None); m, out, *_ = judge(b, flip(house), [(n, flip(l)) for n, l in lane]); assert D == 11 and m > 7 and out > 40, (D, m, out)
    i, deep, D, b = body(5); m, out, *_ = judge(b, flip(house), [(n, flip(l)) for n, l in lane]); assert m == 0 and out < 1, (D, m, out)
    h, g = dict(id='h', a=[10, 0], b=[0, 0], z=[0] * 5, top=9, floors=[], shops=[]), dict(id='n', a=[0, -12], b=[10, -12], z=[0] * 5, floors=[], shops=[], deep=3); two = [flip(Polygon([(0, 0), (10, 0), (10, 5), (0, 5)])), flip(Polygon([(0, 5), (10, 5), (10, 12), (0, 12)]))]      # a house, and its neighbour behind it with a front on the next street
    f = lambda deep, low: through(list(bodies(l := [dict(h, deep=deep), dict(g, top=low)])), l, two, shapely.STRtree(two))
    assert len(f(11, 5)) == 1 and not f(5, 5) and not f(11, 9), (f(11, 5), f(5, 5), f(11, 9)); print('ok')

def main(a):
    if '--test' in a: return test()
    import osm
    rings = [np.array(r) for q in osm.city('houses') for r in q['geometry'].get('rings', [])[:1]]; city = [Polygon(np.c_[osm.xy(r[:, 1], r[:, 0])]).buffer(0) for r in rings]; *_, areas = osm.load(); known = city + [g for t, g in areas.values() if 'building' in t]; tree = shapely.STRtree(known)
    ways = [(q[2] or q[1], LineString(q[4])) for q in json.loads((ROOT / 'far/cache/ways.json').read_text()) if not q[3] and len(q[4]) > 1]; lines = shapely.STRtree([l for _, l in ways]); online = json.loads((ROOT / 'app/places.json').read_text())
    for f in sorted((ROOT / 'parts').glob('*/data/houses.json'), key=lambda f: (f.parts[-3] not in online, f.parts[-3])):
        place = f.parts[-3]
        if [x for x in a if not x.startswith('-')] and place not in a: continue
        d = json.loads(f.read_text()); fronts = [h for h in d if isinstance(h, dict) and 'a' in h and 'b' in h] if isinstance(d, list) else []
        if not fronts: continue
        try: all_ = list(bodies(fronts))
        except RuntimeError as e: print(f'?? {place}: rows.js does not take its list', str(e).strip().splitlines()[-1][:120]); continue
        found = []
        for i, deep, D, b in all_:
            m, out, name, at = judge(b, shapely.union_all([known[k] for k in tree.query(b)]).buffer(.3), [ways[k] for k in lines.query(b)])
            if m > 1 or out > 8: found.append((-m, -out, i, deep, D, name, at))
        print(f'{place}{"" if place in online else " (not online)"}: {len(all_)} fronts, {sum(q[0] < 0 for q in found)} on a way, {sum(q[0] == 0 for q in found)} only outside the houses')
        low = through(all_, fronts, known, tree) if all('top' in h for h in fronts) else []
        for m2, up, i, k, at in low[:12]: print(f'   {i:16} runs {m2} m2 into the lower {k}, {up} m above it, at {at}')
        for m, out, i, deep, D, name, at in sorted(found, key=lambda q: q[:2])[:12]: print(f'   {i:16} {D:4.1f} m deep{"" if deep else " (default)"}, {-m:4.1f} m of {name or "no way"}, {-out:5.1f} m2 outside, at {at}')
if __name__ == '__main__': main(sys.argv[1:])
