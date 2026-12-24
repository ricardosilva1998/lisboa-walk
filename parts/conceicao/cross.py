# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One cross street as a place: floor, feet of the houses, backs, place.json, near.js, both .glb. Copy of make() of parts/baixa_cross/build.py (west session, 23 December); used by build.py here."""
import json, math, pathlib, sys, types; import numpy as np, shapely
from scipy.spatial import cKDTree; from shapely.geometry import Polygon, box; from shapely.ops import unary_union
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True
st = types.ModuleType('study'); st.HERE, st.ROOT, st.X0, st.X1, st.Y0, st.Y1 = W, R, -130, 180, -612, -380; st.CITY = R / 'parts/alfama/cache/r33'; sys.modules['study'] = st      # what the shared tools want to know: which piece of the map
sys.path[:0] = [str(R / 'parts/crucifixo'), str(R / 'parts/alfama')]; import place as C, simple, lines
FAR = json.loads((R / 'far/data/houses.json').read_text())['houses']      # far/ hides a house by this middle
def largest(g): return max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
def make(key, P, F, G, rows):
    H = R / 'parts' / key; (H / 'data').mkdir(parents=True, exist_ok=True); (H / 'cache').mkdir(exist_ok=True); foot = {k: F[f'w{k}'][0] for k in P['houses']}
    others = unary_union([Polygon(json.loads(p.read_text())['outline']).buffer(0) for q in P['others'] if (p := R / f'parts/{q}/place.json').exists()]); solid = unary_union([g for g, *_ in F.values() if not g.is_empty])
    o = unary_union([box(*q) for q in P['ground']] + [g.buffer(.05) for g in foot.values()]).intersection(P['edge']).difference(others.buffer(.02, join_style='mitre')).difference(solid.difference(unary_union(list(foot.values()))).buffer(-.3))
    o = largest(o.buffer(-.4, join_style='mitre').buffer(.4, join_style='mitre')); o = Polygon(o.exterior).simplify(.05); away = [k for k in P['houses'] if not o.contains(shapely.Point((FAR.get(f'w{k}') or FAR[f'r{k}'])[:2]))]
    (H / 'place.json').write_text(json.dumps(dict(name=P['name'], add=P['add'], outline=[[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]], hide=[[[round(x, 1), round(y, 1)] for x, y in foot[k].convex_hull.buffer(-.2).exterior.coords[:-1]] for k in away], noCars=[]), ensure_ascii=False) + '\n')
    T, K = C.clip(o, *G); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lie = np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9; down = lie & (n[:, 2] < 0); T[down] = T[down][:, ::-1]
    S, Q = C.split(T[lie], K[lie]); g_ = np.array([C.KIND[k] for k in Q], 'U8'); g_[(g_ == 'sett') & ((S[:, :, 0].mean(1) < -28) | ((S[:, :, 0].mean(1) > 90) & (S[:, :, 0].mean(1) < 112) & (S[:, :, 1].mean(1) < -539)))] = 'asphalt'      # Rua Áurea (baixa-grid.md, 5) and the south end of Rua da Prata (photo praca-do-comercio 1083) are asphalt; the map changes in the crossing
    s = np.flatnonzero(Q == 'stone'); part = shapely.union_all(shapely.polygons(S[s][:, :, :2])).buffer(.01); small = [q for q in getattr(part, 'geoms', [part]) if q.area < .3]
    if small: g_[s[shapely.contains(shapely.union_all(small).buffer(.01), shapely.points(S[s][:, :, :2].mean(1)))]] = 'groove'      # the simple city's street drains, .6 x .32: iron, not kerb stone
    # the map's pavement has tongues a hand wide past round corners, over the road: away with them, and the upright faces end where the pavement does
    flat, on = shapely.polygons(S[:, :, :2]), np.isin(g_, ['cubes', 'kerb']); road, walk = (shapely.union_all(flat[k]).buffer(.005) for k in (~on, on)); body = walk.buffer(-.15).buffer(.17); m = S[:, :, :2].mean(1); thin = on & ~shapely.contains_xy(body, m) & shapely.contains_xy(road, m); near, V = body.buffer(.12), []
    for t in T[~lie]:
        a, b = max(((t[i], t[j]) for i, j in ((0, 1), (1, 2), (2, 0))), key=lambda q: np.hypot(*(q[1] - q[0])[:2])); d = b[:2] - a[:2]; L = d @ d; seg = shapely.LineString([a[:2], b[:2]])
        if L < 1e-6 or not thin.any() or near.covers(seg) or not road.buffer(.05).covers(seg.difference(near)): V.append(t); continue
        rest = seg.intersection(near)
        for g in getattr(rest, 'geoms', [rest]):
            if g.length < .02: continue
            u = sorted((np.array(q) - a[:2]) @ d / L for q in (g.coords[0], g.coords[-1])); poly = list(t)
            for sign, at in ((1, u[0]), (-1, u[1])):      # cut the triangle at both ends
                w = [sign * ((q[:2] - a[:2]) @ d / L - at) for q in poly]; poly = [r for k in range(len(poly)) for r in ([poly[k]] if w[k] >= 0 else []) + ([poly[k] + (poly[(k + 1) % len(poly)] - poly[k]) * w[k] / (w[k] - w[(k + 1) % len(poly)])] if w[k] * w[(k + 1) % len(poly)] < 0 else [])]
            V += [np.array([poly[0], poly[k], poly[k + 1]]) for k in range(1, len(poly) - 1)]
    print('tongues', int(thin.sum()), 'faces', int((~lie).sum()), '->', len(V)); S, g_, V = S[~thin], g_[~thin], np.array(V).reshape(-1, 3, 3)
    # what is left of a tongue, a few centimetres wide, has road on both sides but none under it: it becomes road, or there would be a slit
    on = np.isin(g_, ['cubes', 'kerb']); road = S[~on].reshape(-1, 3); d, i = cKDTree(road[:, :2]).query(S[:, :, :2].reshape(-1, 2)); low = np.where(d < .02, road[i, 2], S[:, :, 2].ravel() - .13).reshape(-1, 3)      # .13: the map's kerb
    way = shapely.union_all(shapely.polygons(S[~on][:, :, :2])).buffer(.005); d = shapely.distance(way, shapely.points(S[:, :, :2]))
    body = shapely.union_all(shapely.polygons(S[on][:, :, :2])).buffer(.005).buffer(-.1).buffer(.12); tip = on & (d.max(1) < .02) & ~shapely.contains_xy(body, S[:, :, :2].mean(1)); print('tips laid down', int(tip.sum()), S[tip][:, :, :2].mean(1).round(1).tolist()); S = S.copy(); S[tip, :, 2] = low[tip]; g_[tip] = 'asphalt'
    if 'bend' in P: S, V = S.copy(), V.copy(); S[:, :, 2] += P['bend'](S); V[:, :, 2] += P['bend'](V)
    out, mat, uv = [S, V], [g_, np.full(len(V), 'kerb')], [S[:, :, :2], np.stack([V[:, :, 0] + V[:, :, 1], V[:, :, 2]], -1)]
    def add(t, m, u): t, u = np.asarray(t, float), np.asarray(u, float); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] < -1e-9; t[n], u[n] = t[n][:, ::-1], u[n][:, ::-1]; out.append(t); mat.append(np.full(len(t), m)); uv.append(u)
    street = lines.Height(S); lines.kerbs(S, np.where(g_ == 'asphalt', 'sett', g_), add, street)
    # upright kerb faces with pavement, or road, on both sides: leftovers of the map's slivers at round corners
    A, M = np.concatenate(out), np.concatenate(mat); n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); up = np.flatnonzero((M == 'kerb') & (np.abs(n[:, 2]) < .1*np.linalg.norm(n, axis=1))); flat = shapely.polygons(S[:, :, :2]); walk, road = (shapely.union_all(flat[np.isin(g_, k)]).buffer(.01) for k in (['cubes', 'kerb'], ['asphalt', 'sett', 'groove']))
    c, d = (A[up].min(1) + A[up].max(1))[:, :2]/2, n[up][:, :2]/np.linalg.norm(n[up][:, :2], axis=1)[:, None]*.08; side = [np.where(shapely.contains_xy(walk, q), 2, np.where(shapely.contains_xy(road, q), 1, 0)) for q in (c - d, c + d)]; bad = up[(side[0] == side[1]) & (side[0] > 0)]; keep = np.ones(len(A), bool); keep[bad] = False; print('stray kerb faces', len(bad), 'of', len(up))
    out, mat, uv = [A[keep]], [M[keep]], [np.concatenate(uv)[keep]]
    M = np.concatenate(mat); np.savez_compressed(H / 'cache/floors.npz', T=np.concatenate(out).astype('f4'), M=M, uv=(np.concatenate(uv)/np.array([C.SIZE[k] for k in M])[:, None, None]).astype('f4'))
    # houses: feet on our floor, both fronts of a house moved alike
    tree = shapely.STRtree(shapely.polygons(S[:, :, :2]))
    def z(x, y):
        p = shapely.Point(x, y); i = tree.nearest(p); far = tree.geometries[i].distance(p) > 4.5; x, y = shapely.shortest_line(tree.geometries[i], p).coords[0];      # beside city/'s ramp: the height of our edge
        a, b, c = S[i]; k = np.linalg.solve(np.array([b[:2] - a[:2], c[:2] - a[:2]]).T, np.array([x, y]) - a[:2]); return None if far else float(a[2] + k @ [b[2] - a[2], c[2] - a[2]])
    fr = [json.loads(json.dumps(f)) for f in rows if int(f['id'].split('_')[0]) in [*P['houses'], *P.get('only', [])] and f['id'] not in P.get('skip', [])]; walls = []
    for k in [*P['houses'], *P.get('only', [])]:      # only: the simple city's house stays, we set our front before it
        mine = [f for f in fr if f['id'].startswith(f'{k}_')]; old = np.mean([v for f in mine for v in f['z']])
        for f in mine: (ax, ay), (bx, by) = f['a'], f['b']; L = math.dist(f['a'], f['b']); q = ((by - ay)/L, -(bx - ax)/L); f['z'] = [round(v + .13 if (n := z(ax + (bx - ax)*t + q[0]*.4, ay + (by - ay)*t + q[1]*.4)) is None else n, 2) for t, v in zip((.03, .27, .5, .73, .97), f['z'])]      # beyond our floor: the laser's height, .13 up like the others
        lift = np.mean([v for f in mine for v in f['z']]) - old; print(k, 'fronts', len(mine), 'lifted', round(float(lift), 2), 'slope', [round(max(f['z']) - min(f['z']), 2) for f in mine])
        for f in mine: f['base'] = round(f['base'] + lift, 2)
        if k in P.get('only', []): continue
        t, kind = F[f'w{k}'][1:3]; ring = np.array(shapely.geometry.polygon.orient(largest(foot[k]).simplify(.15)).exterior.coords); w = t[kind == 0].reshape(-1, 3); walls += [[*(round(float(v), 2) for v in (*b, *a)), round(float(w[:, 2].min()) - 1, 1), round(float(w[:, 2].max()), 1)] for a, b in zip(ring, ring[1:])]
    np.savez_compressed(H / 'cache/shell.npz', T=(S[:1] - (0, 0, 2)).astype('f4'), C=np.ones((1, 3), 'f4'))      # backs and roofs come from roofs.py; glb.py needs one triangle, 2 m under the ground
    (H / 'data/walls.json').write_text(json.dumps(walls, separators=(',', ':'))); (H / 'data/houses.json').write_text(json.dumps(fr, ensure_ascii=False, separators=(',', ':')))
    C.H = H; src = (R / 'parts/crucifixo/glb.py').read_text().replace('crucifixo_', key + '_'); g = dict(__name__='glb', __file__=str(R / 'parts/crucifixo/glb.py')); exec(compile(src, 'glb.py', 'exec'), g); g['main']()
    print(key, 'outline', round(o.area), 'm2', len(o.exterior.coords), 'corners; middle outside:', away); return o, foot, S, g_
