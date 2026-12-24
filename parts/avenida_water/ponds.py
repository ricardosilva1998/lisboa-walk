# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The long ponds of the Avenida: curved stone rim, sloping lining, water in level pools, low sills it runs over (photos 267, 282, 405). Numbers only, no Blender, no queue:
uv run -q --with numpy --with shapely --with triangle python parts/avenida_water/ponds.py      reads avenida's plan and floor (cache/plan.pkl, cache/ground.npz, never written) -> cache/ponds.npz, data/ponds.json
$PY parts/avenida_water/build.py ponds                                                      -> cache/ponds/ponds.glb, ponds_far.glb (or with `live`: into this folder)
Seam: my rim covers avenida's from the outline to .30 m outside it, 1 cm above theirs; what lies inside the outline (their water, sills, inner walls) is theirs to leave out: data/ponds.json has the outlines."""
import json, math, pathlib, pickle, sys
import numpy as np, shapely, triangle
from shapely import LineString, Polygon, box
HERE = pathlib.Path(__file__).resolve().parent; AV = HERE.parent / 'avenida'; sys.dont_write_bytecode = True; sys.path.insert(0, str(AV))
from map import su, xy
G = np.load(AV / 'cache/ground.npz', allow_pickle=True); LAB = list(G['labels']); S_, Z_, K_ = G['su'], G['z'], G['k']; LIP = .06; GAP = .07      # rim over their bed; water under the lowest spot of its rim
PROFILE = [(.62, -.13), (.285, .035), (.255, .01 + .05), (.03, .06), (.0, .035), (-.045, -.09), (-.17, -.22), (-.40, -.32)]      # (metres outside the outline, height over their rim less 5 cm): a bank that runs on under the bed, so that no gap stays open where their edge is less round than mine; rounded coping, hollow lining (405)
def smooth(q, step, sigma=.45):
    """Closed outline as an even, rounded curve, turning left; points closer together where it bends."""
    c = np.array(shapely.geometry.polygon.orient(q).exterior.coords)[:-1]; ring = LineString(np.vstack([c, c[:1]])); n = int(ring.length / .08); p = shapely.get_coordinates(shapely.line_interpolate_point(ring, np.arange(n) * ring.length / n)); f = np.fft.fftfreq(n, ring.length / n)
    p = np.fft.ifft(np.fft.fft(p @ [1, 1j]) * np.exp(-2 * (np.pi * f * sigma) ** 2)); p = np.stack([p.real, p.imag], 1); t = np.roll(p, -1, 0) - np.roll(p, 1, 0); a = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); bend = np.abs(np.gradient(a)) / .08; w = np.cumsum(.08 / np.clip(step / (1 + 1.6 * bend), .22, step)); m = max(12, int(w[-1]))
    i = np.searchsorted(w, np.arange(m) * w[-1] / m)
    if step > 2: i = np.unique(np.r_[i, [k for e in (66, 68) for k in np.nonzero((p[:, 0] > e) != (np.roll(p[:, 0], -1) > e))[0]]].astype(int))      # long pieces end at avenida's paved ways
    return p[i]
def height():
    """Avenida's rim height at any spot: the nearest points of their rim, by distance."""
    m = K_ == LAB.index('rim'); P, z = S_[m].reshape(-1, 2), Z_[m].reshape(-1)
    def at(q):
        d = np.hypot(*(q[:, None] - P[None]).transpose(2, 0, 1)); i = np.argpartition(d, 8, 1)[:, :8]; w = 1 / (np.take_along_axis(d, i, 1) + .15) ** 2; return (w * z[i]).sum(1) / w.sum(1)
    return at
def noise(p, scale, seed):
    r = np.random.default_rng(seed); out = np.zeros(len(p))
    for k in (1., 1.9, 3.7): a = r.uniform(0, 6.28, (6, 2)); out += sum(np.sin(p @ [np.cos(x), np.sin(x)] * k / scale * 2.2 + y) for x, y in a) / 6 / k
    return out      # about -1 to 1
lin = lambda c: ((np.asarray(c, float) + .055) / 1.055) ** 2.4
STONE, DIRT, MOSS, LINE = lin([.78, .735, .645]), lin([.53, .485, .40]), lin([.38, .385, .235]), lin([.63, .63, .55])
DEEP, SHOAL, FOAM = np.array([.034, .066, .016]), np.array([.16, .21, .10]), np.array([.62, .66, .60])      # water: olive, dark under trees (between 405 and 267), paler where the lining shines through
def sweep(c, rim, far):
    """Rim and lining along the outline c -> mesh in (s, u, z)."""
    P = np.array([(.85, -.17), (.20, .06), (-.40, -.32)] if far else PROFILE); n, k = len(c), len(P); t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; out = np.stack([t[:, 1], -t[:, 0]], 1)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1))]; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; whole = max(1, round(l[-1] / .9))      # stone picture: a whole number of tiles round the pond
    c, out, rim = (np.concatenate([a, a[:1]]) for a in (c, out, rim)); n += 1      # the ring closes with points of its own, or one stretch squeezes the whole picture backwards
    V = np.concatenate([np.c_[c + out * d, rim + h - .05] for d, h in P]); slope = np.gradient(P, axis=0); N = np.stack([-slope[:, 1], slope[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None]; N = np.concatenate([np.c_[out * -a, np.full(n, -b)] for a, b in N])
    i = np.arange(n - 1); j = i + 1; F = []
    for r in range(k - 1): a, b, c_, d = r * n + i, r * n + j, (r + 1) * n + j, (r + 1) * n + i; F += [np.stack([a, b, c_], 1), np.stack([a, c_, d], 1)]
    pts = np.tile(c, (k, 1)); dirt = np.clip(.42 + .5 * noise(pts, 1.6, 1) + .25 * noise(pts, .35, 2), 0, 1); col = STONE * (1 - .55 * dirt[:, None]) + DIRT * .55 * dirt[:, None]
    row = np.repeat(np.arange(k), n); d = P[row, 0]; h = P[row, 1]; inside = np.clip((.02 - d) / .06, 0, 1)[:, None]; col = col * (1 - inside) + LINE * (1 - .3 * dirt[:, None]) * inside
    wet = np.clip((-.02 - h) / .16, 0, 1)[:, None] * inside; col = col * (1 - .75 * wet) + MOSS * .75 * wet; foot = np.clip((.02 - h) / .08, 0, 1)[:, None] * (d > .2)[:, None]; col = col * (1 - foot) + DIRT * .3 * foot
    joint = np.zeros(n); joint[np.unique(np.searchsorted(l[:-1], np.arange(0, l[-1], 1.35)) % (n - 1))] = 1; joint[-1] = joint[0]; col *= (1 - .28 * np.tile(joint, k) * (d > -.01))[:, None]
    return dict(v=V, n=N, c=np.c_[np.clip(col, 0, 1), np.ones(len(V))], uv=np.c_[np.tile(l / l[-1] * whole, k), run[row] / .9], f=np.concatenate(F))
def water(q, pools, far):
    """Level pools and the thin sheets that run from each into the next lower one: one mesh. pools = [(from, to, level)] uphill."""
    V, F, C, k = [], [], [], 0; edge = q.boundary
    for i, (a, b, z) in enumerate(pools):
        for g in shapely.get_parts(q.intersection(box(a, -90, b, 90))):
            if g.geom_type != 'Polygon' or g.area < .02: continue
            step = 9. if far else 1.5; b_ = shapely.segmentize(g.exterior, 1.0 if not far else 9.); c = np.array(b_.coords)[:-1]; x0, y0, x1, y1 = g.bounds; X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step)); I = np.c_[X.ravel(), Y.ravel()]; rows_ = [] if far else [shapely.get_coordinates(shapely.segmentize(p.exterior, 1.3)) for d in (.16, .42) for p in shapely.get_parts(g.buffer(-d)) if p.geom_type == 'Polygon' and not p.is_empty]
            I = I[shapely.contains_xy(g.buffer(-.55 if not far else -.8), *I.T)]; n = len(c); r = triangle.triangulate(dict(vertices=np.vstack([c, *rows_, I]), segments=np.c_[np.arange(n), (np.arange(n) + 1) % n]), 'pQ'); v, f = r['vertices'], r['triangles']; e = v[f]; p, w = e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]; o = p[:, 0] * w[:, 1] < p[:, 1] * w[:, 0]; f = np.where(o[:, None], f[:, ::-1], f)
            d = shapely.distance(shapely.points(v), edge); t = np.exp(-np.maximum(d - .03, 0) / .16)[:, None]; col = DEEP * (1 + .35 * noise(v, 2.4, 5))[:, None]; col = col * (1 - .8 * t) + SHOAL * .8 * t
            V.append(np.c_[v, np.full(len(v), z)]); C.append(col); F.append(f + k); k += len(v)
        if not i: continue
        low = pools[i - 1][2]; cut = q.intersection(LineString([(a, -90), (a, 90)]))      # the sill at a: from this pool down into the one before it
        for g in shapely.get_parts(cut):
            y = np.linspace(g.bounds[1], g.bounds[3], 2 if far else max(3, int(g.length / .28))); m = len(y); drop = z - low; r = np.random.default_rng(int(a * 10)); sway = np.convolve(r.normal(size=m + 6), np.ones(7) / 7, 'valid') * .05; sway = -np.abs(sway)
            P = [(.0, 0.), (-.035, -.012), (-.06, -.045), (-.075, -drop + .004), (-.16, -drop + .010), (-.42, -drop + .003)]; P = [P[0], P[2], P[3]] if far else P; streak = np.clip(-.15 + .6 * r.normal(size=m), .0, 1)
            for (dx, dz), white in zip(P, (0, .5, .7) if far else (0, .15, .6, .8, .55, 0)): V.append(np.c_[a + dx + sway * (dz < -.02) * (1 if white else 2), y, np.full(m, z + dz)]); w = (white * streak)[:, None]; C.append(DEEP * (1.3 if dz > -.004 or not white else .75) * (1 - w) + FOAM * w)
            for s in range(len(P) - 1): i0 = k + s * m + np.arange(m - 1); F += [np.stack([i0, i0 + m, i0 + m + 1], 1), np.stack([i0, i0 + m + 1, i0 + 1], 1)]
            k += len(P) * m
    # level water faces up, the falling sheets face downhill: turned by their height alone, steep ones were holes
    V, F, C = np.vstack(V), np.vstack(F), np.vstack(C); e = V[F]; fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); back = np.where(np.abs(fn[:, 0]) > np.abs(fn[:, 2]), fn[:, 0] > 0, fn[:, 2] < 0)[:, None]; F = np.where(back, F[:, ::-1], F); fn = np.where(back, -fn, fn); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    return dict(v=V, n=N, c=np.c_[np.clip(C, 0, 1), np.ones(len(V))], uv=V[:, :2] / 2.6, f=F)
def world(m):
    x, y = xy(m['v'][:, 0], m['v'][:, 1]); a, b = xy(m['v'][:, 0] + m['n'][:, 0], m['v'][:, 1] + m['n'][:, 1]); m['v'] = np.c_[x, y, m['v'][:, 2]]; m['n'] = np.c_[a - x, b - y, m['n'][:, 2]]; e = m['v'][m['f']]; up = np.einsum('ij,ij->i', np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), m['n'][m['f']].sum(1)) < 0; m['f'] = np.where(up[:, None], m['f'][:, ::-1], m['f']); return m
def main():
    small = shapely.union_all([Polygon(a) for a in S_[np.isin(K_, [LAB.index('water'), LAB.index('weir')])] if a[:, 0].max() < 0]).buffer(.01).buffer(-.01)      # the pond at the border to Restauradores: avenida ends it before its plan does
    rim = height(); P = [q if q.bounds[0] > 0 else small for q in shapely.get_parts(pickle.loads((AV / 'cache/plan.pkl').read_bytes())['ponds']) if q.area > 5]; out, plan = {}, []; bridges = shapely.union_all([box(66, 21.2, 68, 29.9), box(66, -20.6, 68, -11.1)])      # as BRIDGES in avenida's ground.py
    for far in (False, True):
        L = {'pond_stone': [], 'pond_water': []}
        for q in P:
            c = smooth(q, 4.5 if far else .8, .45); z = rim(c); S = Polygon(c); a, _, b, _ = S.bounds; west = q.centroid.y < 0; m = sweep(c, z, far)
            mid = m['v'][m['f']].mean(1); m['f'] = m['f'][~shapely.contains_xy(bridges, mid[:, 0], mid[:, 1])]      # avenida's paved ways lie over the pond
            old = max(1, round((q.bounds[2] - q.bounds[0]) / 5.5)); marks = np.linspace(q.bounds[0], q.bounds[2], old + 1); cuts = [a - 1, *marks[2:-2:2], marks[-2], b + 1] if old > 3 else [a - 1, b + 1]      # two of their steps make one pool; the last one, under the god, stays
            pools = [(s, t, float(z[(c[:, 0] > s) & (c[:, 0] < t)].min()) - GAP) for s, t in zip(cuts, cuts[1:])]
            for i in range(len(pools) - 2, -1, -1): pools[i] = (*pools[i][:2], min(pools[i][2], pools[i + 1][2] - .03))      # each lower than the next one up
            L['pond_stone'].append(m); L['pond_water'].append(water(S.buffer(.02), pools, far))
            if not far: plan.append(dict(west=bool(west), outline=np.round(np.stack(xy(*np.array(shapely.simplify(S, .02).exterior.coords).T), 1), 2).tolist(), pools=[[round(float(v), 2) for v in p] for p in pools])); print('west' if west else 'east', 'curve', len(c), 'pools', [(round(s, 1), round(t, 1), round(h, 2)) for s, t, h in pools])
        for n, l in L.items():
            k = np.cumsum([0] + [len(m['v']) for m in l]); one = {a: np.vstack([m[a] + (i if a == 'f' else 0) for m, i in zip(l, k)]) for a in ('v', 'n', 'c', 'uv', 'f')}; out[n + ('_far' if far else '')] = world(one)
    print({n: len(m['f']) for n, m in out.items()})
    n = lambda e: sum(len(m['f']) for k, m in out.items() if k.endswith('_far') == e); assert n(False) <= 16700 and n(True) <= 1090, 'agreed with avenida: 23,400 near with the new green at the grottoes; far 738 that their light floor saves + 360 they have left at s 340'
    for n, m in out.items():
        assert all(np.isfinite(m[a]).all() for a in 'vnc'), n; u = np.unique(m['f']); re = np.full(len(m['v']), -1); re[u] = np.arange(len(u)); m.update({a: m[a][u] for a in ('v', 'n', 'c', 'uv')}); m['f'] = re[m['f']]
    np.savez_compressed(HERE / 'cache/ponds.npz', **{f'{n}.{a}': x for n, m in out.items() for a, x in m.items()}); (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/ponds.json').write_text(json.dumps(plan))
main()
