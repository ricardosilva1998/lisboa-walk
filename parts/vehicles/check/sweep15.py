# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run --offline --with trimesh --with shapely --with numpy python parts/vehicles/check/sweep15.py : the line 15 tram (three bodies on three bogies) along the line 15 tracks of the walk.
Tracks: line 15 of lines.json. Flat, in plan only. Reads, writes nothing."""
import sys, json, glob, numpy as np, shapely
from shapely import LineString, Polygon, STRtree

sys.dont_write_bytecode = True
# figures: "Running the line 15 tram" in ../NOTES.md
JOINT, BOGIE, WHEELBASE, MAX_JOINT, MAX_BOGIE, RADIUS = 2.067, 9.28, 1.90, 24.8, 14.5, 14
HALF = [(10, 1.2), (10.6, 1.17), (10.9, 1.14), (11.2, 1.11), (11.5, 1.08), (12.01, .9)]      # (from the middle of the car, half width); the last is the rounded end


def outline(y0, y1, extra=()):
    """Points round a body from y0 to y1 (from the middle of the car), every 0.4 m or less: x right, y ahead."""
    ys = np.unique(np.r_[y0, y1, np.arange(y0, y1, .4), [s * y for y, _ in HALF for s in (1, -1) if y0 < s * y < y1], extra])
    hw = np.interp(np.abs(ys), *zip(*HALF))
    ends = [(x, y) for y, h in ((y0, hw[0]), (y1, hw[-1])) for x in np.linspace(-h, h, 7)]
    return np.array([(s * h, y) for s in (1, -1) for y, h in zip(ys, hw)] + ends)


# body outlines, each in its section's own frame; the bellows' ends belong to the sections they are fixed to
BODY = dict(front=outline(2.34, 12.01), middle=outline(-1.80, 1.80), rear=outline(-12.01, -2.34))
MIRROR = (1.38, 9.28 + 1.9)                                                                  # front only, 2.0 to 2.5 m over the rail


class Track:
    def __init__(s, p):
        p = np.asarray(p, float)[:, :2]; p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 1e-3]]
        s.p, s.s = p, np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]

    def at(s, t): return np.array([np.interp(t, s.s, s.p[:, 0]), np.interp(t, s.s, s.p[:, 1])])
    def dir(s, t): return unit(s.at(t + WHEELBASE / 2) - s.at(t - WHEELBASE / 2))           # as a bogie lies on the rails


unit = lambda v: v / np.hypot(*v)
angle = lambda a, b: np.degrees(np.arctan2(a[0] * b[1] - a[1] * b[0], a @ b))               # from a to b


def pose(T, s2):
    """Bogie 2 at s2 -> {section: (origin, forward, y of that origin)}, joint angles, bogie angles. As follow() in the NOTES."""
    h = T.dir(s2); P = T.at(s2); sec = dict(middle=(P, h, 0)); joints, bogies = {}, {}
    for name, d in (('front', 1), ('rear', -1)):
        J = P + h * d * JOINT; a, b = s2 + d * JOINT, s2 + d * 14
        for _ in range(30):
            m = (a + b) / 2
            a, b = (m, b) if np.hypot(*(T.at(m) - J)) < BOGIE - JOINT else (a, m)
        f = unit(T.at(a) - J) * d
        sec[name] = (J, f, d * JOINT); joints[name] = angle(h, f); bogies[name] = angle(f, T.dir(a))
    return sec, joints, bogies


def world(sec, pts):
    o, f, y = sec
    return o + np.outer(pts[:, 0], (f[1], -f[0])) + np.outer(pts[:, 1] - y, f)


# straight track: no bend anywhere
_, j, b = pose(Track([(0, 0), (30, 40), (60, 80)]), 50)
assert max(map(abs, [*j.values(), *b.values()])) < 1e-6, (j, b)

# ---------- tracks
sys.path[:0] = ['far', 'city']
import osm
_, _, _, T, L, A = osm.load()
LINES = json.load(open('parts/vehicles/lines.json')); TRACKS = {k: LINES[k]['points'] for k in ('15_west', '15_east')}      # as they run, bends eased (lines.py)
prata = json.load(open('city/data/rua-da-prata.json'))

# ---------- what stands around
M = np.load('far/cache/mesh.npz'); KINDS = json.load(open('far/data/index.json'))['kinds']; X, K = M['X'][:, :, :2], M['K']
near = shapely.buffer(shapely.multilinestrings([LineString(Track(p).p) for p in TRACKS.values()]), 8); shapely.prepare(near)
keep = shapely.intersects_xy(near, *X.mean(1).T)


def ground(*names):
    t = X[keep & np.isin(K, [KINDS.index(n) for n in names])]
    a = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])
    return STRtree(shapely.polygons(t[np.abs(a) > 1e-4]))                                    # upright faces have no area in plan


ROAD, PAVE, GROUND = ground('asphalt', 'sett', 'tram', 'tram_up', 'rail', 'lane', 'ballast'), ground('pavement'), ground(*KINDS)

houses = {k: g for k, (t, g) in A.items() if t.get('building') not in (None, 'no', 'roof') and g.intersects(near)}
NAMES = list(houses); HOUSE = [houses[k] for k in NAMES]
posts, walls = [(*p, .2, 'mast') for p in prata['masts']] + [(*prata['stop'], .1, 'stop post')], []
for f in sorted(glob.glob('parts/*/walk.json') + glob.glob('parts/*/data/walk.json') + glob.glob('parts/*/data/solid.json') + glob.glob('parts/*/data/things.json')):
    if 'chiado_next' in f: continue
    d = json.load(open(f)); part = f.split('/')[1]
    for p in d.get('posts', []):
        x, y, r = (p['x'], p['y'], p['r']) if isinstance(p, dict) else p[:3]
        posts.append((x, y, r, part))
    for w in d.get('walls', []):
        a = [w[k] for k in ('ax', 'ay', 'bx', 'by', 'z0', 'z1')] if isinstance(w, dict) else w[:6]
        if a[5] - a[4] > 1: walls.append((LineString([a[:2], a[2:4]]), part))
PT, PR = STRtree(shapely.points([p[:2] for p in posts])), np.array([p[2] for p in posts])
HT, WT = STRtree(HOUSE), STRtree([w for w, _ in walls])
roads = [(t['name'], L[i]) for i, t in T.items() if 'highway' in t and 'name' in t]
RT = STRtree([g for _, g in roads])
where = lambda p: f'({p[0]:.0f}, {p[1]:.0f}) {roads[RT.nearest(shapely.points(p))][0]}'

# ---------- run
for name, line in TRACKS.items():
    Tr = Track(line); S = np.arange(12.5, Tr.s[-1] - 12.5, .5)
    J, Bg, body, at, mir = [], [], [], [], []
    for i, s2 in enumerate(S):
        sec, j, b = pose(Tr, s2)
        J.append(max(map(abs, j.values()))); Bg.append(max(map(abs, b.values())))
        for n, pts in BODY.items():
            w = world(sec[n], pts); body.append(w); at.append(np.full(len(w), i))
        mir.append(world(sec['front'], np.array([MIRROR]))[0])
    J, Bg, P, at = np.array(J), np.array(Bg), np.vstack(body), np.r_[np.concatenate(at), np.arange(len(S))]
    here = Tr.at(S).T
    print(f'\n== {name}: {Tr.s[-1]:.0f} m, {len(S)} places')

    def bends(v, limit, what):
        over = v > limit; i = v.argmax()
        runs = np.split(np.flatnonzero(over), np.flatnonzero(np.diff(np.flatnonzero(over)) > 4) + 1) if over.any() else []
        print(f'   {what}: largest {v[i]:.1f} deg at {where(here[i])}; limit {limit}: ' + ('passed' if not len(runs) else f'EXCEEDED in {len(runs)} places, {over.sum() * .5:.0f} m'))
        for r in sorted(runs, key=lambda r: -v[r].max())[:4]: print(f'      {v[r].max():.1f} deg over {len(r) * .5:.1f} m at {where(here[r[v[r].argmax()]])}')

    bends(J, MAX_JOINT, 'joint'); bends(Bg, MAX_BOGIE, 'bogie')
    a, m, c = Tr.at(S - 4).T, here, Tr.at(S + 4).T      # radius: circle through three points 4 m apart
    cr = np.abs((m - a)[:, 0] * (c - a)[:, 1] - (m - a)[:, 1] * (c - a)[:, 0])
    R = np.linalg.norm(m - a, axis=1) * np.linalg.norm(c - m, axis=1) * np.linalg.norm(c - a, axis=1) / np.maximum(2 * cr, 1e-9)
    print(f'   smallest curve radius {R.min():.1f} m at {where(here[R.argmin()])}; under {RADIUS} m for {(R < RADIUS).sum() * .5:.0f} m')

    pts = shapely.points(P)
    print(f'   far ground under {100 * len(np.unique(GROUND.query(shapely.points(here), predicate="intersects")[0])) / len(S):.0f} % of the track')
    on = np.unique(PAVE.query(pts, predicate='intersects')[0])
    if len(on):
        (i, _), d = ROAD.query_nearest(pts[on], return_distance=True, all_matches=False)
        deep = np.zeros(len(P)); deep[on[i]] = d; k = deep.argmax()
        bad = np.zeros(len(S), bool); bad[PAVE.query(shapely.points(here), predicate='intersects')[0]] = True
        k2 = np.where(bad[at[:len(P)]], 0, deep).argmax()
        print(f'   the track itself lies on far pavement for {bad.sum() * .5:.0f} m; with the track on the road: body {0 if bad[at[k2]] else deep[k2]:.2f} m over at {where(P[k2])}, '
              f'over by more than 0.1 m along {len(np.unique(at[:len(P)][(deep > .1) & ~bad[at[:len(P)]]])) * .5:.0f} m')
        print(f'   body over the kerb: {deep[k]:.2f} m at {where(P[k])}; over by more than 0.1 m along {len(np.unique(at[:len(P)][deep > .1])) * .5:.0f} m of track')
    else: print('   body over the kerb: nowhere')

    Q = np.vstack([P, mir]); q = shapely.points(Q)                                       # the mirror counts against posts and houses
    # posts: clearance from the outline to the post's skin; 0 = touches or the post is inside the body
    (i, k), d = PT.query(q, predicate='dwithin', distance=4), None
    if len(i):
        d = np.hypot(*(Q[i] - np.array([p[:2] for p in posts])[k]).T) - PR[k]; n = d.argmin(); x, y, r, part = posts[k[n]]
        print(f'   nearest post: {max(d[n], 0):.2f} m, {part} post r {r} at {where((x, y))}; {len(set(k[d < .1]))} posts closer than 0.1 m')
    else: print('   no post within 4 m')
    crossed = set(HT.query(LineString(Tr.p), predicate='intersects'))
    for label, tree, geo, names in (('house (map outline)', HT, HOUSE, NAMES), ('wall (walk collision)', WT, [w for w, _ in walls], [p for _, p in walls])):
        (i, k), dd = tree.query_nearest(q, return_distance=True, all_matches=False, max_distance=6)
        if label.startswith('house'):
            ok = ~np.isin(k, list(crossed)); i, k, dd = i[ok], k[ok], dd[ok]
        if not len(i): print(f'   no {label} within 6 m'); continue
        n = dd.argmin()
        print(f'   nearest {label}: {dd[n]:.2f} m, {names[k[n]]} at {where(Q[i[n]])}; closer than 0.1 m along {len(np.unique(at[i[dd < .1]])) * .5:.0f} m')
    for h in crossed: print(f'   track runs through the outline of {NAMES[h]} {A[NAMES[h]][0].get("name", "")} at {where(shapely.get_coordinates(HOUSE[h].intersection(LineString(Tr.p)))[0])}')
