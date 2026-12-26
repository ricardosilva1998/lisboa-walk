# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Mouraria -> near.glb, light.glb, in plain Python, no Blender. First floors.py, floors.py light, floors.py view, fronts.py, roofs.py (uv, about a minute each), then
uv run -q --with numpy --with "shapely>=2.1" python parts/mouraria/build.py
The house fronts are not in here: near.js lets parts/chiado/rows.js build them. The old Blender version: cache/build.blender.py."""
import json, math, pathlib, sys
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from glb import Glb, noise
# paving pictures of the other parts (inside parts/): colour, relief, metres they cover, roughness
PICS = dict(mixed=('ground/tex/mixed_c.webp', 'ground/tex/mixed_n.webp', 3, .75), cubes=('alfama/tex/cubes_c.webp', 'alfama/tex/cubes_n.webp', 3, .72), sett=('alfama/tex/sett_c.webp', 'alfama/tex/sett_n.webp', 4, .62), kerb=('calcada_square/tex/kerb_color.webp', 'calcada_square/tex/kerb_normal.webp', 2.4, .75), step=('calcada_square/tex/lioz_color.webp', 'calcada_square/tex/lioz_normal.webp', 2.4, .7), soil=('castle/tex/gravel.webp', 'castle/tex/gravel_n.webp', 3, .95), whitewash=('alfama/tex/church_plaster_c.webp', 'alfama/tex/church_plaster_n.webp', 3, .9))
PICS['lioz'] = PICS['step']; PICS['yard'] = PICS['soil']
# kind of ground in cache/*.npz: material, how the walk sounds and counts it, tint, colour from far
KINDS = dict(calcada=('cubes', 'calcada', (1, .99, .97), (.40, .385, .355)), sett=('sett', 'sett', (1, 1, 1), (.125, .125, .13)), lane=('mixed', 'calcada', (1, 1, 1), (.121, .105, .086)), kerb=('kerb', 'calcada', (.92, .9, .86), (.36, .34, .31)), tread=('step', 'steps', (.90, .87, .82), (.42, .40, .37)), riser=('step', 'steps', (.72, .69, .64), (.33, .31, .28)),
    lioz=('lioz', 'calcada', (.95, .93, .9), (.5, .48, .44)), yard=('yard', 'loose', (.62, .60, .57), (.26, .23, .19)), hill=('soil', 'grass', (.42, .46, .30), (.12, .13, .07)), rubble=('whitewash', 'calcada', (.80, .76, .68), (.45, .42, .36)), concrete=('whitewash', 'calcada', (.74, .71, .65), (.42, .40, .35)))      # upright faces: old whitewashed walls (403, 404)
def read(name):
    """Triangles, kind of each, level or upright, texture coordinates."""
    d = np.load(HERE / f'cache/{name}.npz'); T = d['V'][d['F']].astype(float); K = d['mats'][d['M']].astype(str); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); q = a > 1e-9; T, K, n = T[q], K[q], n[q]/a[q][:, None]
    return T, K, n[:, 2] > .3, n
def rope(p, q, sag, r, sides, step):
    """Tube hanging from p to q: triangles."""
    p, q = np.array(p, float), np.array(q, float); k = max(3, round(np.linalg.norm(q - p)/step)); t = np.linspace(0, 1, k + 1); c = p + (q - p)*t[:, None]; c[:, 2] -= 4*sag*t*(1 - t); u = (q - p)[:2]/np.linalg.norm((q - p)[:2]); e = np.array([-u[1], u[0], 0]); a = np.arange(sides)*math.tau/sides
    R = r if np.ndim(r) == 0 else np.array(r)[np.arange(k + 1) % len(r)][:, None, None]; v = c[:, None] + R*(np.cos(a)[None, :, None]*e + np.sin(a)[None, :, None]*np.array([0, 0, 1.])); j = np.arange(sides); m = (j + 1) % sides
    return np.concatenate([np.stack([v[i, j], v[i, m], v[i + 1, m]], 1) for i in range(k)] + [np.stack([v[i, j], v[i + 1, m], v[i + 1, j]], 1) for i in range(k)])
def box(o, half, up=0.):
    """Upright box: middle of its foot, half sizes, height."""
    v = np.array([[x*half[0], y*half[1], z*up] for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) + o; return v[np.array([[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7], [4, 5, 6], [4, 6, 7]])]
PLANTS = [(484, 81, 5.2, 0), (481, 79, 4.4, 1), (567.5, 57.5, 5.4, 2)]      # two trees of the map in the yard over Beco do Jasmim; the one before the pink house (405, 407), its spot read off the photo, 3 m sure
TINSEL = dict(red=(.42, .012, .016), yellow=(.62, .40, .015), green=(.02, .20, .06), wire=(.012, .012, .013))
def things():
    """Stair rails (408), tinsel and cables, all in one mesh with a colour per triangle."""
    T, c = [], []; add = lambda t, k: (T.append(t), c.append(np.tile(k, (len(t), 1))))
    for r in json.loads((HERE / 'cache/plan.json').read_text())['rails']:
        for a, b in zip(r, r[1:]): add(rope((*a[:2], a[2] + .92), (*b[:2], b[2] + .92), 0, .024, 6, 9), (.36, .37, .38)); add(rope((*a[:2], a[2] + .50), (*b[:2], b[2] + .50), 0, .014, 5, 9), (.36, .37, .38))
        for a in r: add(box(a, (.022, .022), .92), (.36, .37, .38))
    for k, *p, sag in json.loads((HERE / 'data/lines.json').read_text()): add(rope(p[:3], p[3:], sag, .009 if k == 'wire' else (.055, .035, .06, .04), 4 if k == 'wire' else 6, .5 if k == 'wire' else .12), TINSEL[k])
    f = next(f for f in json.loads((HERE / 'data/houses.json').read_text()) if f['id'] == 'w245163101_0'); a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/np.linalg.norm(b - a); o = np.array([d[1], -d[0]])      # the marble plaque on Casa da Severa, between two doors (501), without its words
    for half, up, z, out, col in ((.27, .42, 1.95, .05, (.70, .68, .63)), (.21, .30, 2.01, .062, (.60, .575, .52))):
        t = box(np.zeros(3), (half, .012), up); t = np.concatenate([(a + d*2.62 + o*out) + t[..., :1]*d + t[..., 1:2]*o, t[..., 2:] + float(np.interp(2.62/np.linalg.norm(b - a)*8, range(9), f['z'])) + z], -1); add(t if np.cross(t[0, 1] - t[0, 0], t[0, 2] - t[0, 0])[:2] @ -o > 0 else t[:, ::-1], col)
    return np.concatenate(T), np.concatenate(c)
def tree(x, y, z, h, seed, fine):
    """Olive-like tree: leaning trunk, seven boughs, crown of single leaves (from afar an uneven ball)."""
    R = np.random.default_rng(seed); T, c = [], []; top = np.array([x + R.normal(0, .3), y + R.normal(0, .3), z + h*.45]); w = h*.40; mid = np.array([x, y, z + h*.66]); bark = (.115, .095, .075)
    def add(t, col): T.append(t); c.append(np.broadcast_to(col, (len(t), 3)))
    add(rope((x, y, z - .15), top, 0, .11 if fine else .13, 7 if fine else 4, .8), bark)
    a = np.arange(7)*.9 + R.uniform(0, .5, 7)
    if fine: [add(rope(top - (0, 0, .2), mid + [w*.7*math.cos(q), w*.7*math.sin(q), h*R.uniform(-.05, .2)], -.2, .035, 5, .7), bark) for q in a]
    lump = lambda d: 1 + .20*np.sin(3*d[:, 0] + seed) + .16*np.sin(4*d[:, 1] + 2*seed) + .10*np.sin(5*d[:, 2])
    if not fine:
        u, v = np.meshgrid(np.linspace(0, math.tau, 9), np.linspace(0, math.pi, 6)); d = np.stack([np.sin(v)*np.cos(u), np.sin(v)*np.sin(u), np.cos(v)], -1); p = mid + d*np.array([w, w, h*.30])*lump(d.reshape(-1, 3)).reshape(6, 9, 1)*.9
        add(np.concatenate([np.stack([p[:-1, :-1], p[1:, :-1], p[1:, 1:]], 2).reshape(-1, 3, 3), np.stack([p[:-1, :-1], p[1:, 1:], p[:-1, 1:]], 2).reshape(-1, 3, 3)]), (.095, .115, .055)); return np.concatenate(T), np.concatenate(c)
    n = round(130*h*h); d = R.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; e = R.uniform(.55, 1.02, n); p = mid + d*np.array([w, w, h*.30])*(e*lump(d))[:, None]      # leaves near the skin of the crown, where one sees them
    l = R.normal(size=(n, 3)) + [0, 0, -.3]; l /= np.linalg.norm(l, axis=1)[:, None]; s = np.cross(l, R.normal(size=(n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]; L = R.uniform(.07, .13, n)[:, None]; A, B, C, D = p - l*L, p + s*L*.42, p + l*L, p - s*L*.42
    col = np.array([.135, .165, .075])*(R.uniform(.6, 1.3, n)*np.interp(e, (.55, 1), (.45, 1.05))*np.interp(d[:, 2], (-1, 1), (.65, 1.15)))[:, None]
    for q in ((A, B, C), (A, C, D), (A, C, B), (A, D, C)): add(np.stack(q, 1), col)
    return np.concatenate(T), np.concatenate(c)
def ground(g, T, K, up, n):
    """Paving with its pictures: one mesh for each kind, level and upright apart; colour wanders a little over metres."""
    assert set(K) <= set(KINDS), set(K) - set(KINDS)
    for k in sorted(set(K)):
        pic, sound, tint, _ = KINDS[k]; col, nor, size, rough = PICS[pic]
        for flat, name in ((True, 'floor_' + sound), (False, 'side')):
            q = (K == k) & (up == flat); t = T[q]
            if not len(t): continue
            p = t.reshape(-1, 3); a = np.abs(np.repeat(n[q], 3, 0)).argmax(1)[:, None]; uv = np.where(a == 0, p[:, [1, 2]], np.where(a == 1, p[:, [0, 2]], p[:, [0, 1]]))/size; uv[:, 1] = 1 - uv[:, 1]
            shade = np.array(tint)*(1 + .10*noise(p[:, :2], 9, 3) + .09*noise(p[:, :2], 2.6, 4))[:, None]; g.mesh(f'{name}_{k}', t, shade.reshape(-1, 3, 3), f'mouraria_{name}_{k}', rough, uv.reshape(-1, 3, 2), (col, nor), smooth=flat and pic in ('sett', 'cubes', 'mixed', 'yard', 'soil'))
def under(T, K, up, S):
    """Ground nobody sees and which must not fill doors and windows from behind: inside a house no upright face and no yard; paving stays for the recess of a door."""
    H = shapely.polygons(S[:, :, :2]); H = shapely.union_all(shapely.make_valid(H[shapely.area(H) > 1e-7])).buffer(.02)      # what the drawn houses cover (the map's outlines are larger here and there: 170 m2 of holes)
    mid = shapely.points(T.mean(1)[:, :2]); whole = shapely.polygons(T[:, :, :2]); deep = lambda r, q: shapely.contains(H.buffer(r), q)
    return ~np.where(up, np.where(np.isin(K, ('yard', 'hill')), deep(0, whole), deep(-.4, whole)), deep(-.3, mid) | before(T))
def low(T, K, up):
    """Yards and banks stay under the foot of a house front, from .6 m before it to 3 m behind: they rose through the front and stood in the lane as white slabs. Houses of Martim Moniz count too."""
    T = T.copy(); q = np.isin(K, ('yard', 'hill')) & up; flat = T[q].copy(); tree = shapely.STRtree(shapely.polygons(flat[:, :, :2])); n = 0; P = T.reshape(-1, 3); own = np.repeat(q, 3); side = np.repeat(~up, 3)
    for f in [f for w in ('mouraria', 'martim_moniz') for f in json.loads((HERE.parent / w / 'data/houses.json').read_text())]:
        a, b = np.array(f['a']), np.array(f['b']); L = np.hypot(*(b - a)); d = (b - a)/L; s = (P[:, :2] - a) @ d; o = (P[:, :2] - a) @ np.array([d[1], -d[0]]); foot = np.interp(s/L*8, range(9), f['z']) + .03
        for i in np.where((own | side) & (s > -.1) & (s < L + .1) & (o < .6) & (o > -min(f.get('deep', 11), 3)) & (P[:, 2] > foot))[0]:
            if side[i]:      # only the wall under such a yard: its upper edge lies on the yard
                on = False
                for j in tree.query(shapely.Point(P[i, :2]), 'dwithin', .03):
                    t = flat[j]; w = np.linalg.lstsq(np.c_[t[:, :2], np.ones(3)], t[:, 2], rcond=None)[0]; on |= abs(w @ (*P[i, :2], 1) - P[i, 2]) < .08
                if not on: continue
            P[i, 2] = foot[i]; n += 1
    print(n, 'corners of yards and banks lowered to the foot of a front'); return P.reshape(-1, 3, 3)
def before(T):
    """Upright ground faces on the line of a front, up to .6 m before it, that rise over its foot: retaining walls of the yard behind."""
    m = T.mean(1); out = np.zeros(len(T), bool); scarp = shapely.dwithin(shapely.LineString(json.loads((HERE / 'cache/plan.json').read_text())['scarp']), shapely.points(m[:, :2]), .05)      # the wall between two streets begins at the corner of a front
    for f in json.loads((HERE / 'data/houses.json').read_text()):
        a, b = np.array(f['a']), np.array(f['b']); L = np.hypot(*(b - a)); d = (b - a)/L; s = (m[:, :2] - a) @ d; q = (m[:, :2] - a) @ np.array([d[1], -d[0]]); out |= (s > -.1) & (s < L + .1) & (q > -.5) & (q < .6) & (T[:, :, 2].max(1) > np.interp(s/L*8, range(9), f['z']) + .5)
    return out & ~scarp
def clear(T, C):
    """The plain bodies of the houses that have no roof of their own (data/roofs.json brings back and party walls along), without the walls that stand less than a metre behind a door or window of its front."""
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; n = np.cross(e1, e2); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; keep = ~shapely.contains(shapely.union_all([shapely.Polygon(r['ring']) for r in json.loads((HERE / 'data/roofs.json').read_text())]).buffer(.3), shapely.points(T.mean(1)[:, :2]))
    for f in json.loads((HERE / 'data/houses.json').read_text()):
        a, b = np.array(f['a']), np.array(f['b']); L = np.hypot(*(b - a)); d = (b - a)/L; o = np.array([-d[1], d[0], 0]); base = f.get('base', (max(f['z']) + min(f['z']))/2); wall = np.abs(n @ o) > .8
        for x, z, w, h in [(x, base, w, h) for x, w, h, *_ in f['shops']] + [(x, base + q[0], .9, 2) for q in f['floors'] for x in f['bays']]:
            for u in (-.4, 0, .4):
                for v in (.15, .5, .85):
                    s = np.array([*(a + d*(x + u*w)), z + v*h]) - o*.05 - T[:, 0]; p = np.cross(o, e2); det = (e1*p).sum(1); det = np.where(np.abs(det) < 1e-9, 1e-9, det); i = (s*p).sum(1)/det; q = np.cross(s, e1); j = q @ o/det; t = (e2*q).sum(1)/det
                    keep &= ~(wall & (i >= 0) & (j >= 0) & (i + j <= 1) & (t > 0) & (t < 1.05))
    return T[keep], C[keep]
def skirt():
    """Stone foot under every front: rows.js takes the wall .9 m down but paints that piece almost black: a dark gap on slopes and stairs."""
    out = []
    for f in json.loads((HERE / 'data/houses.json').read_text()):
        a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/np.hypot(*(b - a)); p = np.linspace(a, b, len(f['z'])) - np.array([d[1], -d[0]])*-.055; z = np.array(f['z']); hi, lo = np.c_[p, z - .005], np.c_[p, z - 4]
        out += [np.stack([lo[:-1], lo[1:], hi[1:]], 1), np.stack([lo[:-1], hi[1:], hi[:-1]], 1)]
    return np.concatenate(out)
def sink(T):
    """Plain bodies a metre deeper: their walls ended up to .6 m over the ground beside them."""
    T = T.copy(); p = T.reshape(-1, 3); _, k = np.unique(np.round(p[:, :2], 2), axis=0, return_inverse=True); k = k.ravel(); low = np.full(k.max() + 1, np.inf); np.minimum.at(low, k, p[:, 2]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); wall = np.repeat(np.abs(n[:, 2]) < .1*np.linalg.norm(n, axis=1), 3); p[wall & (p[:, 2] < low[k] + .02)] -= (0, 0, 1); return T
def apron():
    """Ground a step beyond the border, 3 cm lower: the simple city online (15:42) and its next build (19:57, which data/outline.json follows) end differently at (445, -3)."""
    T = np.load(HERE.parent.parent / 'far/cache/mesh.npz')['X'].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[(n[:, 2] > .5*np.linalg.norm(n, axis=1)) & (np.hypot(*(T.mean(1)[:, :2] - (445.2, -3.3)).T) < 3)]; return T - (0, 0, .03)      # shortcut: this one place, all along the border if the two cities differ elsewhere
def lip(flat):
    """Upright strip, seen from both sides, along the border where our stairs and the simple city's slope beside them lie at different heights: one looked through between them."""
    ring = shapely.Polygon(json.loads((HERE / 'place.json').read_text())['outline']).exterior; city = np.load(HERE.parent.parent / 'far/cache/mesh.npz')['X'].astype(float); lo, hi = np.array(ring.bounds[:2]) - 2, np.array(ring.bounds[2:]) + 2; city = city[((city.max(1)[:, :2] > lo) & (city.min(1)[:, :2] < hi)).all(1)]; n = np.cross(city[:, 1] - city[:, 0], city[:, 2] - city[:, 0]); city = city[n[:, 2] > .5*np.linalg.norm(n, axis=1)]
    def heights(T, p):
        tree = shapely.STRtree(shapely.polygons(T[:, :, :2])); z = np.full(len(p), np.nan); i, j = tree.query(shapely.points(p), 'intersects'); a, b, c = T[j, 0], T[j, 1], T[j, 2]; n = np.cross(b - a, c - a); v = a[:, 2] - ((p[i] - a[:, :2])*n[:, :2]).sum(1)/n[:, 2]; np.fmax.at(z, i, v); return z
    d = np.arange(0, ring.length, .1); p = np.array([ring.interpolate(v).coords[0] for v in d]); q = np.roll(p, -1, 0); m, t = (p + q)/2, (q - p)/np.maximum(np.linalg.norm(q - p, axis=1), 1e-9)[:, None]; o = np.c_[t[:, 1], -t[:, 0]]*(1 if ring.is_ccw else -1); ours, theirs = heights(flat, m - o*.04), heights(city, m + o*.04)
    mm = shapely.Polygon(json.loads((HERE.parent / 'martim_moniz/place.json').read_text())['outline']).buffer(.4); k = np.flatnonzero(~shapely.contains_xy(mm, *m.T) & (np.abs(ours - theirs) > .015) & (np.abs(ours - theirs) < 1.2)); lo, hi = np.fmin(ours, theirs)[k] - .06, np.fmax(ours, theirs)[k]; A, B, C, D = np.c_[p[k], lo], np.c_[q[k], lo], np.c_[q[k], hi], np.c_[p[k], hi]; print(len(k)/10, 'm of border closed, up to', round(float((hi - lo - .06).max()), 2), 'm')
    return np.concatenate([np.stack(v, 1) for v in ((A, B, C), (A, C, D), (A, C, B), (A, D, C))])
def strips(T, K, up):
    """Yard narrower than 3 m between a street and a house is a leftover of the map: paved like the lanes, where it is flatter than 25 %, else grass."""
    q = up & (K == 'yard'); P = shapely.polygons(T[q][:, :, :2]); A = shapely.union_all(shapely.make_valid(P[shapely.area(P) > 1e-7])).buffer(.02); K = K.astype('<U12'); thin = np.flatnonzero(q)[~shapely.contains(A.buffer(-1.5).buffer(1.6), shapely.points(T[q].mean(1)[:, :2]))]; n = np.cross(T[thin, 1] - T[thin, 0], T[thin, 2] - T[thin, 0]); K[thin] = np.where(n[:, 2] > .97*np.linalg.norm(n, axis=1), 'lane', 'hill'); return K
def backs(flat):
    """Bare back and side walls of the houses with a roof of their own: small windows with stone frames on the backs, old plaster patches on all. What stands behind a neighbour or a front stays empty."""
    R = json.loads((HERE / 'data/roofs.json').read_text()); ring = {r['id']: shapely.Polygon(r['ring']) for r in R}; T, C, count, mid = [], [], [0, 0], flat.mean(1)
    fronts = [(np.array(f['a']), np.array(f['b'])) for f in json.loads((HERE / 'data/houses.json').read_text())]
    for r in R:
        g = np.random.default_rng(int(''.join(c for c in r['id'] if c.isdigit())) % 2**32)
        for i, k in enumerate(r['sides']):
            a, b = np.array(r['ring'][i]), np.array(r['ring'][(i + 1) % len(r['ring'])]); L = np.hypot(*(b - a))
            if k not in 'bp' or L < 3: continue
            d = (b - a)/L; o = np.array([d[1], -d[0]]); at = lambda s, z, out: np.array([*(a + d*s + o*out), z]); foot = lambda s: float(mid[np.argmin(((mid[:, :2] - (a + d*s + o*.8))**2).sum(1)), 2])
            def free(s, z):
                p = a + d*s
                if any(z < q['z'] + .5 and ring[q['id']].distance(shapely.Point(p + o*.6)) < .5 for q in R if q is not r): return False
                return all(shapely.LineString([u, v]).distance(shapely.Point(p)) > 1.2 for u, v in fronts)
            def bar(s0, s1, z0, z1, out, col):
                f = np.array([at(s, z, w) for w in (0, out) for s, z in ((s0, z0), (s1, z0), (s1, z1), (s0, z1))]); t = f[np.array([[4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])]; T.append(t); C.append(np.tile(col, (len(t), 1)))
            taken, bays, stone = [], max(1, round((L - 1.2)/3.4)), (.60, .56, .48)
            for s in (np.arange(bays) + .5)*L/bays + g.uniform(-.25, .25, bays) if k == 'b' else ():
                w, h = (.27, .55) if (small := g.random() < .35) else (.40, 1.10)
                for z in np.arange(r['z'] - 1.0 - h, foot(s) + 1.5, -3.0):
                    if g.random() < .42 or not free(s, z + h/2): continue
                    for q in ((s - w - .09, s - w, z - .02, z + h + .1), (s + w, s + w + .09, z - .02, z + h + .1), (s - w, s + w, z + h, z + h + .1)): bar(*q, .035, stone)
                    sash = (.50, .49, .45) if g.random() < .7 else (.03, .09, .05); bar(s - w - .14, s + w + .14, z - .1, z, .08, stone); bar(s - w, s + w, z, z + h, .006, (.030, .036, .042)); bar(s - .022, s + .022, z, z + h, .02, sash)
                    if not small: bar(s - w, s + w, z + h*.62, z + h*.62 + .04, .02, sash)
                    taken.append((s, z + h/2)); count[0] += 1
            low = foot(L/2)
            for _ in range(int(g.poisson(L*max(0, r['z'] - low)/38))):
                s, z, u, v = g.uniform(.8, L - .8), g.uniform(low + .3, max(low + .4, r['z'] - .8)), g.uniform(.35, 1.1), g.uniform(.25, .8)
                if not u*1.1 < s < L - u*1.1 or z + v*1.1 > r['z'] - .1 or any(abs(s - p) < u + .6 and abs(z - q) < v + .8 for p, q in taken) or not free(s, z): continue
                p = np.array([at(s + u*x*math.cos(y), z + v*x*math.sin(y), .008) for x, y in zip(g.uniform(.65, 1.1, 11), np.arange(11)/11*math.tau)]); T.append(np.stack([np.tile(at(s, z, .008), (11, 1)), p, np.roll(p, -1, 0)], 1)); C.append(np.tile(((.44, .39, .31), (.52, .50, .45), (.36, .27, .20))[g.integers(3)], (11, 1))); taken.append((s, z)); count[1] += 1
    t = np.concatenate(T); print(count[0], 'back windows,', count[1], 'plaster patches,', len(t), 'triangles'); return t, np.concatenate(C)
def dark():
    """Black sheet behind every closed shutter: the house is hollow, sunlight came through the slats."""
    out = []
    for f in json.loads((HERE / 'data/houses.json').read_text()):
        a, b = np.array(f['a']), np.array(f['b']); L = np.hypot(*(b - a)); d = (b - a)/L; o = np.array([d[1], -d[0]])
        for s, w, h, *k in f['shops']:
            if k[0] != 'shutter': continue
            e = max(.05, s - w/2 - .25), min(L - .05, s + w/2 + .25); z = np.interp(s/L*8, range(9), f['z']); c = [np.array([*(a + d*u - o*.42), v]) for u, v in ((e[0], z - .3), (e[1], z - .3), (e[1], z + h + .3), (e[0], z + h + .3))]; out += [np.array(c[:3]), np.array([c[0], c[2], c[3]])]
    return np.array(out)
def main():
    near, far, tri = Glb(), Glb(), lambda c: np.repeat(np.asarray(c, float)[:, None], 3, 1)
    T, K, up, n = read('ground'); T = low(T, K, up); S = np.load(HERE / 'cache/shell.npz'); q = under(T, K, up, S['T'].astype(float)); print(int((~q).sum()), 'of', len(q), 'ground triangles under houses left out'); T, K, up, n = T[q], K[q], up[q], n[q]; K = strips(T, K, up); foot = skirt(); near.mesh('foot', foot, np.array((.62, .57, .49)), 'mouraria_foot', .9); t, c = backs(T[up]); near.mesh('backs', t, tri(c), 'mouraria_backs', .7); near.mesh('lip', lip(T[up]), np.array((.55, .52, .46)), 'mouraria_foot', .9); near.mesh('dark', dark(), np.array((.012, .011, .010)), 'mouraria_dark', 1.); R = apron(); T, K, up, n = np.concatenate([T, R]), np.concatenate([K, np.full(len(R), 'lane')]), np.concatenate([up, np.full(len(R), True)]), np.concatenate([n, np.tile((0, 0, 1.), (len(R), 1))]); ground(near, T, K, up, n); shell = clear(S['T'].astype(float), S['C'].astype(float)); shell = sink(shell[0]), shell[1]; print(len(S['T']) - len(shell[0]), 'triangles of plain bodies left out'); near.mesh('shell', shell[0], tri(shell[1]), 'mouraria_shell', .9); t, c = things(); near.mesh('things', t, tri(c), 'mouraria_things', .5)
    flat = T[up]; mid = flat.mean(1)[:, :2]; crowns = [], []
    for x, y, h, seed in PLANTS:
        z = float(flat[np.argmin(((mid - (x, y))**2).sum(1))][:, 2].mean())
        for fine, out in ((True, crowns[0]), (False, crowns[1])): out.append(tree(x, y, z, h, seed, fine))
    t, c = (np.concatenate(q) for q in zip(*crowns[0])); near.mesh('trees', t, tri(c), 'mouraria_trees', .85)
    F, FK, fup, _ = read('floor')      # carries the walking all the time, never drawn (near.js)
    for s in sorted({KINDS[k][1] for k in set(FK)}):
        q = fup & np.isin(FK, [k for k in KINDS if KINDS[k][1] == s])
        if q.any(): far.mesh('walk_' + s, F[q], np.ones(3), 'mouraria_floor_' + s, .9)
    V, VK, vup, _ = read('view'); V = low(V, VK, vup); q = under(V, VK, vup, S['T'].astype(float)); V, VK = V[q], strips(V[q], VK[q], vup[q]); t, c = (np.concatenate(q) for q in zip((V, np.array([KINDS[k][3] for k in VK])), shell, *crowns[1])); far.mesh('light_view', t, tri(c), 'mouraria_shell', .9)
    for f, g, most in (('near', near, 250000), ('light', far, 40000)):
        g.save(HERE / f'{f}.glb'); n = {m['name']: g.J['accessors'][m['primitives'][0]['indices']]['count']//3 for m in g.J['meshes']}; print(f, round((HERE / f'{f}.glb').stat().st_size/1e6, 2), 'MB', sum(n.values()), 'triangles', n); assert sum(n.values()) < most
if __name__ == '__main__': main()
