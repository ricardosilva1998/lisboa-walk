#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Known mistakes in one street, found by a program instead of read in a rule:     python3 tools/street.py <place>     (--test: the rules, seconds; --all: also kerb and slit, of which 4 in 22 were real)
A list of places to LOOK AT, not a gate: about 4 in 10 lines are real, and it misses more than half of the known mistakes. A clean run proves nothing.
Before the first picture and after each change. Cuts the simple city along the outline as a release does (a copy in parts/sky/cache/streetcheck/runs/<place>/), then one line for each finding: kind, where, what [rule of docs/way/].
WALK=<site folder> before it: that site instead of the project. Exit code 0 nothing found, 1 findings, 2 a check did not run: then its kinds are NOT clean.
Calls tools/holes.py, tools/seams.py, tools/zonecheck.py --no-browser, parts/chiado/rows.check.mjs; its own: kerb, slit, twice, wall, post, same, dummies, picture. What no program here sees: docs/study/street-check.md"""
import collections, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
if __name__ == '__main__' and 'HOLES_IN' not in os.environ:
    os.environ['HOLES_IN'] = '1'; os.execvp('python3', ['python3', str(ROOT / 'tools/slot.py'), 'uv', 'run', '-q', '--with', 'numpy', '--with', 'shapely>=2.1', '--with', 'embreex', '--with', 'pillow', '--with', 'triangle', 'python', __file__, *sys.argv[1:]])
import numpy as np, shapely
sys.path.insert(0, str(ROOT / 'tools'))
import holes, seams
SITE, C = seams.SITE, .05      # C: metres between two rays straight down
found, lost = [], []
def tell(kind, at, what, rule, eye=None): found.append(dict(kind=kind, at=None if at is None else [round(float(v), 2) for v in at], what=what, rule=rule, eye=None if eye is None else [round(float(v), 2) for v in eye])); print(f'{kind:9}{f"({at[0]:.1f}, {at[1]:.1f})" if at is not None else "":18}{what}{"" if eye is None else f", seen from ({eye[0]:.1f}, {eye[1]:.1f})"}   [{rule}]', flush=True)
def call(args, **env): return subprocess.run([str(a) for a in args], cwd=ROOT, capture_output=True, text=True, env={**{k: v for k, v in os.environ.items() if k not in ('HOLES_IN', 'WALK', 'SLOT_CALC')}, **env})

def cut(place):      # the site a visitor will get: everything linked, only far/ copied and cut (docs/study/test/cutsite.sh, for any site)
    S = ROOT / 'parts/sky/cache/streetcheck/runs' / place; shutil.rmtree(S, ignore_errors=True); (S / 'far').mkdir(parents=True)
    for f in SITE.iterdir():
        if f.name not in ('far', 'graphify-out', '.git'): (S / f.name).symlink_to(f)
    for f in (SITE / 'far').iterdir():
        if f.name not in ('tiles', 'data'): (S / 'far' / f.name).symlink_to(f)
    subprocess.run(['cp', '-c', '-R', SITE / 'far/tiles', SITE / 'far/data', S / 'far/'], check=True)
    online = json.loads((SITE / 'app/places.json').read_text()); (S / 'places.json').write_text(json.dumps(sorted({*online, place})))
    r = call([sys.executable, 'far/cutlines.py', S / 'far', S / 'parts', S / 'places.json'])
    if r.returncode: sys.exit(f'the city could not be cut: {r.stderr[-400:]}')
    return S

def groups(P, r=.3):      # points nearer than r to each other are one finding: lists of numbers
    if not len(P): return []
    tree = shapely.STRtree(shapely.points(P)); i, j = tree.query(shapely.points(P), 'dwithin', r); up = np.arange(len(P))
    while True:
        new = up.copy(); np.minimum.at(new, i, up[j])
        if (new == up).all(): break
        up = new[new]
    return [np.flatnonzero(up == k) for k in np.unique(up)]
size = lambda P: float(np.hypot(*np.ptp(P, 0)))

def behind(q, lines, deep=4.):      # in the house behind one of the fronts, doorways included
    out = np.zeros(len(q), bool)
    for a, b in lines: u = (b - a) / math.dist(a, b); d = q - a; s, o = d @ u, d @ [u[1], -u[0]]; out |= (s > -.1) & (s < math.dist(a, b) + .1) & (o < .03) & (o > -deep)
    return out

def ground(world, own, tri, land, city, area, eyes, lines):      # eyes: where people walk; lines: the fronts, [a, b] with the street on the right. Kerb faces that are not drawn, slits beside the floor, floor drawn twice. city[mesh]: belongs to the simple city; area: a polygon
    up = world.n[:, 2] > .7; m2 = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; mid = tri.mean(1); down = np.tile([0., 0., -1.], (len(mid), 1))
    low = up & (np.abs(land.first(np.c_[mid[:, :2], mid[:, 2] + 2], down)[0] - 2) < .5); n = own.max() + 1
    floor = (np.bincount(own, m2 * low, n) > .4 * np.bincount(own, m2, n))[own] | city[own] & low      # a mesh that is mostly floor: no cars, no furniture
    x0, y0, x1, y1 = area.bounds; X, Y = np.meshgrid(np.arange(x0, x1, C) + .017, np.arange(y0, y1, C) + .013, indexing='ij'); on = shapely.contains_xy(area, X, Y); q = np.stack([X[on], Y[on]], 1); d = np.tile([0., 0., -1.], (len(q), 1))
    h = land.first(np.c_[q, np.full(len(q), 400.)], d)[0]; ok = np.isfinite(h); q, d = q[ok], d[ok]; top = 400 - h[ok] + 1.3; o = np.c_[q, top]
    F = holes.Scene(tri[floor], world.side[floor]); of = own[floor]; t, p = F.look(o, d)[:2]; z = np.where(t < 4.3, top - t, np.nan); drawn = world.look(o, d)[0] < 4.3
    # twice: the next floor just under the first one
    s = np.isfinite(z); t2, p2 = F.look(np.c_[q[s], z[s] - 1e-4], d[s])[:2]; a, b = of[p[s]], of[np.maximum(p2, 0)]; double = (p2 >= 0) & (a != b) & (F.n[p2, 2] > .7) & (t2 < np.where(city[a] != city[b], .02, .0024)); two = q[s][double]
    grid = np.full((*X.shape, 2), np.nan); bare = np.zeros(X.shape, bool); I, J = np.nonzero(on); I, J = I[ok], J[ok]; grid[I, J, 0] = z; bare[I, J] = ~drawn
    open_, slit = [], []
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):      # from each point to its neighbour
        A = np.full(X.shape, False); i, j = np.nonzero(np.isfinite(grid[..., 0])); k, l = i + di, j + dj; ins = (k >= 0) & (l >= 0) & (k < X.shape[0]) & (l < X.shape[1]); i, j, k, l = i[ins], j[ins], k[ins], l[ins]
        dz = grid[k, l, 0] - grid[i, j, 0]; w = np.array([di, dj, 0.]); step = (dz > .04) & (dz < .3)
        for pick, to, deep, heights in ((step, open_, C + .1, (.5,)), (bare[k, l], slit, 1.5 * C, (.1, .5, 1.))):
            a = np.stack([X[i, j], Y[i, j], grid[i, j, 0]], 1)[pick]; b = np.stack([X[k, l], Y[k, l]], 1)[pick]; shut = np.zeros(len(a), bool)
            for f in heights: shut |= world.look(a + np.c_[np.zeros((len(a), 2)), f * dz[pick] if to is open_ else np.full(len(a), f)], np.tile(w, (len(a), 1)))[0] < deep
            if to is slit: shut |= behind(b, lines)
            to.append(np.c_[b, dz[pick], a][~shut])
    def seen(P, kind):      # from where on the street one sees it, or None: no yards, no roofs. A kerb or a slit: one sees through where the face or the floor should be, not only a joint or the foot of the wall behind it
        P = P[np.linspace(0, len(P) - 1, 6).astype(int)]; o = P[:, 3:] + [0, 0, .04] if kind == 'twice' else np.c_[P[:, :2], P[:, 5] + (P[:, 2] / 2 if kind == 'kerb' else 0)]
        for e in eyes[np.argsort(np.hypot(*(eyes[:, :2] - o[len(o) // 2, :2]).T))[:12]]:
            v = o - e; l = np.linalg.norm(v, axis=1)
            if l.min() < 25 and (world.look(np.tile(e, (len(o), 1)), v / l[:, None])[0] > l + {'kerb': .1, 'slit': .05, 'twice': -.03}[kind]).any(): return e
    out = []
    for kind, P, least in (('kerb', np.concatenate(open_), .2), ('slit', np.concatenate(slit), .4), ('twice', np.c_[two, np.zeros(len(two)), two, z[s][double]], .7)):
        for g in groups(P[:, :2]):
            if size(P[g, :2]) >= least and len(g) >= least / C / 2 and (kind != 'twice' or len(g) * C * C >= .3) and (e := seen(P[g], kind)) is not None: out.append((e, kind, P[g][len(g) // 2][[0, 1, -1]], size(P[g, :2]), float(np.median(P[g, 2])), len(g) * C * C))
    return out

def fronts(world, own, mine, houses):      # mine: the place's meshes without the fronts themselves. Something of the place as high as the house stands before its front: straight at the front, and along it. (spot, metres before the front, metres wide, house)
    F = [h for h in houses if isinstance(h, dict) and 'a' in h and 'b' in h and 'top' in h]; lines = shapely.linestrings([[h['a'], h['b']] for h in F]) if F else []; out = []
    for n, h in enumerate(F):
        a, b = np.array(h['a'], float), np.array(h['b'], float); L = math.dist(a, b); z = np.atleast_1d(h.get('z', h.get('base', 0))); base, top = float(max(z)), min(float(h['top']) - 1.5, float(max(z)) + 12)
        if L < 1 or top - base < 3: continue
        u = (b - a) / L; w = np.array([u[1], -u[0]]); s = np.arange(-.45, L + .5, .1); H = np.arange(base + .6, top, .5); reach = 1.8; p = a + np.outer(s, u) + w * reach      # w: out of the wall
        far = np.array([shapely.distance(shapely.points(p), l).min() if len(s) else 9 for k, l in enumerate(lines) if k != n] or [9.]); clear = np.min([shapely.distance(shapely.points(p), l) for k, l in enumerate(lines) if k != n] or [np.full(len(p), 9.)], 0) > .4
        o = np.array([[*q, k] for q in p for k in H]); t, tr = world.look(o, np.tile([*-w, 0.], (len(o), 1)))[:2]; before = ((t < reach - .28) & mine[own[np.maximum(tr, 0)]]).reshape(len(s), -1); full = (before.mean(1) > .9) & clear
        for g in groups(np.c_[s[full], 0 * s[full]], .25):
            k = np.flatnonzero(full)[g]; d = reach - np.median(t.reshape(len(s), -1)[k][before[k]]); wide = .1 * len(k)
            if wide < .6 * L and not any(math.dist(q[0], a + u * s[k].mean() + w * d) < 1 for q in out): out.append((a + u * s[k].mean() + w * d, d, wide, h.get('id')))
        for off in (.4, .8):      # a wall across: seen along the front only
            o = np.array([[*(a + u * .3 + w * off), k] for k in H]); t = world.look(o, np.tile([*u, 0.], (len(o), 1))); hit = (t[0] < L - .6) & mine[own[np.maximum(t[1], 0)]]
            if hit.mean() > .9 and np.ptp(np.quantile(t[0][hit], [.1, .9])) < .3 and not any(math.dist(q[0], a + u * (.3 + np.median(t[0]))) < 1.5 for q in out): out.append((a + u * (.3 + np.median(t[0][hit])) + w * off, off, 0., h.get('id')))
    return out

def same(houses, shows):      # one pattern everywhere; shows: the kit deals out ten displays by itself. (kind, text, rule)
    H = [h for h in houses if isinstance(h, dict)]; rail, rows, ground, shop = [], [], [], []
    for h in H:
        f = [q for q in h.get('floors', []) if len(q) > 2]; rail += {q[3] for q in f if len(q) > 3 and q[2] and q[3]}; rows += [q[2] for q in f if q[2]]; ground.append((h.get('ground'), h.get('stone'), h.get('head'), h.get('band'))); shop += [str(s[3]) for s in h.get('shops', []) if len(s) > 3 and not re.match('house|shutter|garage', str(s[3]))]
    out = []
    for name, had, share, least in (('railing', rail, .75, 6), ('kind of balcony', rows, .8, 12), ('ground floor (wall, stone, arches, height)', ground, .75, 6)):
        if len(had) >= least and (top := collections.Counter(had).most_common(1)[0])[1] >= share * len(had): out.append(('same', f'the same {name} on {top[1]} of {len(had)}: {top[0]}', 'houses 8'))
    dolls = [s for s in shop if s.startswith('clothes') or s.startswith('display') and not shows]
    if len(dolls) >= 4 and len(dolls) > len(shop) / 3: out.append(('dummies', f'{len(dolls)} of {len(shop)} shop windows show dummies', 'houses 7'))
    return out

def listed(place):      # the houses of a place, [] if it keeps no such list
    f = SITE / 'parts' / place / 'data/houses.json'; H = json.loads(f.read_text()) if f.exists() else []; return H if isinstance(H, list) else next((v for v in H.values() if isinstance(v, list)), [])
ends = lambda houses: [(np.array(h['a'], float), np.array(h['b'], float)) for h in houses if isinstance(h, dict) and 'a' in h and 'b' in h and h['a'] != h['b']]

def pictures(folder):      # pictures older than what they show
    made = [f for f in [*folder.glob('*.glb'), *folder.glob('data/*.json'), folder / 'near.js'] if f.exists()]; new = max(made, key=lambda f: f.stat().st_mtime, default=None)
    old = [f for f in [*folder.glob('shots/*.jpg'), *folder.glob('shots/*.png')] if new and f.stat().st_mtime < new.stat().st_mtime - 60]
    if old: tell('picture', None, f'{len(old)} pictures in shots/ are older than {new.name}: {", ".join(f.name for f in old[:4])}', 'checks 3')

def test():
    B = holes.box; floor = lambda *b: B(b[0], b[1], -1, b[2], b[3], b[4]); land = holes.Scene(B(-20, -20, -1, 20, 20, 0)); area = shapely.box(-6, -6, 6, 6)
    def kinds(*pieces, city=()): t = np.concatenate(pieces); own = np.repeat(np.arange(len(pieces)), [len(p) for p in pieces]); return {g[1] for g in ground(holes.Scene(t, 0), own, t, land, np.array([k in city for k in range(len(pieces))]), area, np.array([[-3., -1, 1.65]]), [])}
    road, walk = floor(-20, -20, 0, 20, 0), floor(0, -20, 20, 20, .12)
    assert not kinds(road, walk), 'a closed kerb'
    assert kinds(road, B(0, -20, -1, 20, 20, .12, leave=(0,))) == {'kerb'}, 'a kerb without a face'
    turned = walk.copy(); face = np.ptp(walk[:, :, 0], 1) == 0; turned[face] = turned[face][:, ::-1]; assert kinds(road, turned) == {'kerb'}, 'its face looks the wrong way'
    assert kinds(road, floor(.1, -20, 20, 20, 0)) == {'slit'} and not kinds(road, floor(.1, -20, 20, 20, 0), B(.02, -20, -1, .08, 20, 5)), 'a slit, and none where a wall stands in it'
    assert kinds(road, floor(0, -20, 20, 20, 0), floor(-3, -3, -1, 3, .01), city=(2,)) == {'twice'}, 'the city under the floor'
    house = B(0, 0, -.5, 8, 6, 10); h = [dict(id='h', a=[0, 0], b=[8, 0], z=[0], top=10)]
    def before(*more): t = np.concatenate([house, *more]); return [round(q[1], 1) for q in fronts(holes.Scene(t, 0), np.zeros(len(t), int), np.array([True]), h)]
    assert not before() and before(B(2, -.9, -.5, 2.6, 0, 9)) == [.9] and not before(B(2, -.9, 3, 4, 0, 3.2)) and before(B(3, -1.5, -.5, 3.02, 0, 10)), 'a pillar and a wall across stand before the front, a balcony does not'
    r = [dict(floors=[[4, 'fr', 'c', 'bars'], [7, 'fr', 'e', 'bars']], shops=[[1, 2, 3, 'clothes'], [3, 2, 3, 'cafe']], ground=str(k), band=k) for k in range(8)]; assert [q[0] for q in same(r, True)] == ['same', 'dummies']
    for k in range(4): r[k]['floors'][0][3] = r[k]['floors'][1][3] = 'lace'; r[k]['shops'][0][3] = 'cakes'
    assert not same([*r, *r[:4]], True), 'two railings, few dummies'
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / 'shots').mkdir(); shot, model = t / 'shots/a.jpg', t / 'part.glb'; shot.touch(); model.touch(); pictures(t); assert not found; os.utime(shot, (1e9, 1e9)); pictures(t); assert [q['kind'] for q in found] == ['picture']
    print('ok'); return 0

def main(a):
    if '--test' in a: return test()
    place = a[0] if a and not a[0].startswith('-') else ''
    if not seams.found(place): print(__doc__); return 2
    S = cut(place); d = json.loads((SITE / 'parts' / place / 'place.json').read_text()); area = shapely.Polygon(d['outline']).buffer(0); online = json.loads((SITE / 'app/places.json').read_text()); beside = [n for n in seams.neighbours(place) if n in online]
    log = (S / 'seams.log').open('w'); border = subprocess.Popen(['python3', 'tools/seams.py', place, *(['--with', ','.join(beside)] if beside else ['--alone'])], cwd=ROOT, stdout=log, stderr=log, env={**{k: v for k, v in os.environ.items() if k not in ('HOLES_IN', 'SLOT_CALC')}, 'WALK': str(S)})      # the only browser, on the MacBook if it is there: the rest runs meanwhile
    data = SITE / 'parts' / place / 'data/houses.json'; houses = listed(place)
    pictures(SITE / 'parts' / place)
    for q in same(houses, 'show.js' in (SITE / 'parts/chiado/rows.js').read_text()): tell(q[0], None, *q[1:])
    if houses:
        r = call(['node', 'parts/chiado/rows.check.mjs', data], KIT=str(SITE)); why = re.search(r'(?:AssertionError.*?|Error): (.*)', r.stderr)
        if r.returncode and 'Assertion' in r.stderr: tell('rows', None, why[1][:220], 'houses 7')
        elif r.returncode: lost.append(f'rows.check.mjs: {(why[1] if why else r.stderr[-200:])[:160]}')
    r = call(['python3', 'tools/zonecheck.py', place, '--no-browser'], WALK=str(S))
    for l in r.stdout.splitlines():
        if l.startswith('BAD') and l.split()[1] != 'rows' or l.startswith('look windows'): m = re.search(r'\((-?\d+), (-?\d+)\)', l); tell('zone', [float(v) for v in m.groups()] if m else None, l[5:].strip()[:260], 'zonecheck.py')
    r = call(['node', 'tools/street.mjs', place], WALK=str(S))
    if r.returncode: lost.append(f'street.mjs: {r.stderr[-200:]}')
    else:
        for x, y, z in json.loads(r.stdout.splitlines()[-1])['found']: tell('post', (x, y), f'a post {z:.1f} m high stands in the road', 'CONTRACT.md, small objects')
    x0, y0, x1, y1 = area.bounds; holes.OVER = [str(S)]; holes.OUT.mkdir(parents=True, exist_ok=True); f = f'{place}-street-{os.getpid()}'; c = area.centroid
    holes.dump([place, *beside], [((c.x, c.y), (x0 - 12, y0 - 12, x1 + 12, y1 + 12))], f, over=S); j, world, want, land, own, tri = holes.load(holes.OUT / f'{f}-0'); of = np.array([m['place'] for m in j['meshes']])
    if j['state'].get(place) != 'full': lost.append(f'the place did not load: {j["state"]}')
    if lost and 'did not load' in lost[-1]: tri = np.zeros((0, 3, 3))      # nothing of it is judged then
    way = np.concatenate([np.array(w[4], float)[:, :2] for w in json.loads((ROOT / 'far/cache/ways.json').read_text()) if len(w[4])]); way = way[shapely.contains_xy(area.buffer(4), *way.T)][::3]; h = land.first(np.c_[way, np.full(len(way), 400.)], np.tile([0., 0., -1.], (len(way), 1)))[0]; eyes = np.c_[way, 401.65 - h][np.isfinite(h)]
    if not len(eyes): lost.append('no mapped street crosses the outline: kerb, slit and twice have nobody to see them')
    hidden = 0; lines = ends(houses); indoors = lines + [l for n in beside for l in ends(listed(n))]
    for eye, kind, p, wide, dz, m2 in () if not len(tri) else ground(world, own, tri, land, of == 'city', area.buffer(2.5), eyes, lines):
        if kind != 'twice' and '--all' not in a: hidden += 1; continue
        tell(kind, p, {'kerb': f'step of {dz * 100:.0f} cm without a face, {wide:.1f} m long: one looks under the stone', 'slit': f'no ground beside the floor, {wide:.1f} m long', 'twice': f'floor drawn twice in one plane, {m2:.1f} m2'}[kind], {'kerb': 'ground 9, light 1', 'slit': 'ground 10', 'twice': 'light 4, ground 7'}[kind], eye)
    for p, off, wide, name in () if not len(tri) else fronts(world, own, (of == place) & ~np.array([bool(re.match('rows', m['name'])) for m in j['meshes']]), houses): tell('wall', p, f'as high as the house, {off:.1f} m before the front of {name}, {wide:.1f} m wide', 'measuring 1')
    r = call(['python3', 'tools/holes.py', place, '--over', S, *(['--with', ','.join(beside)] if beside else ['--alone'])])
    if r.returncode == 2: lost.append('holes.py: ' + r.stdout[-300:])
    else:
        for q in json.loads((holes.OUT / f'{place}.json' if beside else holes.OUT / f'{place}-alone.json').read_text())['faults']:
            real = q['picture'] > (.05 if 'rows' in q['what'] else .02) and 'side_wall' not in q['what'] and not any(shapely.distance(shapely.Point(q['at'][:2]), shapely.LineString(l)) < .6 for l in lines) if q['kind'] == 'bare' else q['picture'] >= (.005 if q['kind'] == 'void' and q['wide'] >= 2 else .01) and (q['kind'] != 'through' or q['low'] < q['pos'][2] - 1)      # a wall in the plane of a front has that front before it; the kit's fronts and side walls carry their windows in other meshes or colours; a house that stands lower on purpose is looked over, not through
            if real: tell('empty' if q['kind'] == 'bare' else 'hole', q['at'], f'{"bare wall" if q["kind"] == "bare" else q["kind"]}, {q["wide"]:.1f} m, {q["picture"]:.1%} of the picture: {q["what"][:90]}', 'houses 1' if q['kind'] != 'bare' else 'CONTRACT.md, bare walls', q['pos'])
    code = border.wait(); text = (S / 'seams.log').read_text()
    if code == 2: lost.append('seams.py: ' + text[-300:])
    for l in text.splitlines():
        if m := re.match(r'(BAD |look) (\w+)\s+(.*?)\s{2,}to (.*?)\s+([\d.]+) m, .*worst at \((-?[\d.]+), (-?[\d.]+)\)', l):
            if m[2] != 'feet' and float(m[5]) >= (3 if m[2] == 'colour' else .5) and not behind(np.array([[float(m[6]), float(m[7])]]), indoors, 12)[0]: tell('border', (float(m[6]), float(m[7])), f'{m[2]} {m[3]} against {m[4]}, {m[5]} m', 'houses 5' if m[2] == 'colour' else 'ground 4')
    for l in lost: print(f'?? NOT CHECKED: {l}')
    if hidden: print(f'{hidden} of kerb and slit not shown, mostly false alarms: --all')
    print(f'{place}: {len(found)} findings ' + ', '.join(f'{n} {k}' for k, n in collections.Counter(q['kind'] for q in found).most_common()) + (f'; {len(lost)} checks did not run' if lost else '')); (S.parent / f'{place}.json').write_text(json.dumps(found, indent=1, ensure_ascii=False))
    return 2 if lost else int(bool(found))

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
