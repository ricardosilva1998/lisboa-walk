# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua dos Douradores in three places, because the crossings of Assunção (west) and São Nicolau (Conceição session) lie between: parts/douradores_north, _mid, _south. No Blender, one minute; first houses.py:
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/douradores/build.py
The way of parts/baixa_cross/build.py, used as it is; ours: the pieces and one front that stands on a neighbour's ground."""
import json, pathlib, subprocess, sys; import numpy as np, shapely; from shapely.geometry import box
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True; sys.path.insert(0, str(R / 'parts/baixa_cross')); import build as X
C, simple = X.C, X.simple; simple.X0, simple.X1, simple.Y0, simple.Y1 = 95, 185, -520, -90
ALL = (-1e3, 1e3)
PLACES = dict(      # city/'s own floor ends 22.8 m beside the middle of Rua da Prata: on a slant, x 130.37 to 129.98 in Santa Justa, 127.25 to 126.8 in Vitória. We reach under its lowest corner: a straight edge at 130.3 and 127.2 left a gap nobody could cross
    douradores_north=dict(name='Rua dos Douradores', add='addDouradoresNorth', edge=ALL, others=['figueira', 'fanqueiros', 'cross_assuncao_east'], ground=[(139, -256.6, 149, -118.5), (129.95, -191.4, 161, -170.8)],
        houses=[97475296, 97475376, 97475310, 100546821, 100546805, 100546808, 100546768, 100546790, 97475304, 97475314, 97475384, 100546733, 100546788, 100546763, 97475383, 100546744, 100546797]),
    douradores_mid=dict(name='Rua dos Douradores', add='addDouradoresMid', edge=ALL, others=['fanqueiros', 'cross_assuncao_east', 'nicolau_east'], ground=[(136.5, -400.7, 147, -265), (126.78, -354.6, 159, -331.4)],
        houses=[689734951, 689734950, 689734946, 100546751, 100546819, 100546730, 100546741, 906283998, 689734952, 689734945]),
    douradores_south=dict(name='Rua dos Douradores', add='addDouradoresSouth', edge=ALL, others=['fanqueiros', 'nicolau_east', 'conceicao_east'], ground=[(135, -480.2, 145, -448)],
        houses=[97476153, 97476166, 96319781, 96319684, 96319662]))
PRATA = {97475383: 126.7, 100546744: 126.6, 100546797: 125.2, 689734952: 125.0, 689734945: 123.7}      # west of this x the house stands in city/
OTHERS = {'97476164': 'douradores_mid', '1400852': 'douradores_mid', '96319790': 'douradores_south'}      # only a front is ours: the body is city/'s or Fanqueiros'
WHITE = [(-190.4, -171.4), (-345.0, -333.2)]; RAMP, STRIP = 1.2, .3      # Santa Justa and Vitória: the white paving runs level through our lane (photos 503, 502); the map has setts and kerbs there. RAMP: metres in which the setts come up to a pale stone STRIP across the mouth
def cut(T, K, y):
    """triangles cut along a line of equal y: the map's kerb fronts are up to 17 m long and C.clip keeps upright ones whole"""
    d = T[:, :, 1] - y; m = (d.min(1) < -1e-3) & (d.max(1) > 1e-3); out, kind = [T[~m]], [K[~m]]
    for t, e, k in zip(T[m], d[m], K[m]):
        for side in (e, -e):
            q = []
            for i in range(3):
                j = (i + 1) % 3
                if side[i] >= 0: q.append(t[i])
                if side[i] * side[j] < 0: q.append(t[i] + (t[j] - t[i]) * side[i] / (side[i] - side[j]))
            new = np.array([[q[0], q[i], q[i + 1]] for i in range(1, len(q) - 1)]); out.append(new); kind.append(np.full(len(new), k, K.dtype))
    return np.concatenate(out), np.concatenate(kind)
def white(T, K):
    for y in {y for w in WHITE for y in w}: T, K = cut(T, K, y)
    cuts = sorted({-520, -90, *(y + d for a, b in WHITE for y, d in ((a, 0), (a, RAMP), (a, RAMP + STRIP), (b, 0), (b, -RAMP), (b, -RAMP - STRIP)))}); out = [C.clip(box(95, a, 185, b), T, K) for a, b in zip(cuts, cuts[1:])]; T, K = (np.concatenate(q) for q in zip(*out)); K = K.copy()
    c = T.mean(1); near = (np.abs(c[:, 0] - 143.5) < 8) & np.any([(c[:, 1] > a) & (c[:, 1] < b) for a, b in WHITE], 0); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lie = np.abs(n[:, 2]) > .3 * np.linalg.norm(n, axis=1) + 1e-9
    key = lambda p: (round(p[0] * 100), round(p[1] * 100)); lane = near & lie & (K == 'sett'); assert lane.any(); S = T[near & lie & (K != 'sett') & (K != 'stone')]; tree = shapely.STRtree(shapely.polygons(S[:, :, :2])); pave = {}
    far_in = lambda y: max(min(y - a, b - y) for a, b in WHITE); flat = np.array([far_in(y) > RAMP for y in c[:, 1]])
    old = np.concatenate([T[lane & ~flat], C.split(T[lane & flat], K[lane & flat], .6)[0]])      # short edges: long ones left slits beside the pavement, which is cut otherwise. Not on the ramps: lines.kerbs needs the edges both sides share
    for p in old.reshape(-1, 3):      # height of the pavement beside the lane's edge
        if key(p) in pave or not len(i := tree.query(shapely.Point(p[:2]), 'dwithin', .02)): continue
        u, v, w = S[max(i, key=lambda j: tree.geometries[j].area)]; k = np.linalg.solve(np.array([v[:2] - u[:2], w[:2] - u[:2]]).T, p[:2] - u[:2]); pave[key(p)] = u[2] + k @ [v[2] - u[2], w[2] - u[2]]
    up = lambda y: max(min(1, max(0, min(y - a, b - y) / RAMP)) for a, b in WHITE); seen = {}
    new = np.array([[[x, y, z + up(y) * (pave.get(key((x, y)), z + .12) - z)] for x, y, z in t] for t in old]); face = []
    for t in new:
        for i in range(3): seen.setdefault(frozenset((key(t[i]), key(t[i - 1]))), []).append((t[i], t[i - 1], t[i - 2]))
    for e, q in seen.items():      # what is left of the kerb's front beside the two ramps
        if len(q) > 1 or any(k not in pave for k in e) or len({k[1] for k in e}) == 1: continue
        if max(pave[key(v)] - v[2] for v in q[0][:2]) < .005: continue      # level already: a face without height draws a dark line
        p, r, inner = q[0]; P, Q = (np.array([*v[:2], pave[key(v)]]) for v in (p, r)); quad = [[p, r, Q], [p, Q, P]]
        if np.cross(r - p, Q - p + [0, 0, 1e-6]) @ (inner - p) < 0: quad = [f[::-1] for f in quad]
        face += quad
    kind = np.array([(lambda d: 'sett' if d < RAMP else 'square')(far_in(t[:, 1].mean())) for t in new], K.dtype)
    old_kerb = near & lie & (K == 'stone') & np.array([far_in(y) > RAMP + STRIP for y in c[:, 1]])      # lies on the paving: away with it, it does not cross the white
    stone = new[[RAMP < far_in(t[:, 1].mean()) < RAMP + STRIP for t in new]] + [0, 0, .012]      # lies on the paving: kerb stone does not carry the walking
    keep = ~lane & ~old_kerb & ~(near & ~lie); print('white crossings:', len(new), 'lane triangles level,', len(face), 'faces beside the ramps'); return np.concatenate([T[keep], new, stone, np.array(face)]), np.concatenate([K[keep], kind, np.full(len(stone) + len(face), 'stone', K.dtype)])
ROOFS = '--roofs' in sys.argv      # off until the roofs session gives its word: make.py could wall up windows (their message of 23 December). Then WITH as they wrote, in NOTES.md
def glb(H):
    """both files again, with the ground session's basalt setts: a picture of 3 m, its rows across the lane"""
    C.H = H; src = (R / 'parts/crucifixo/glb.py').read_text().replace('crucifixo_', H.name + '_')
    for a, b in (("'sett', .92, (7.5, 3.75)", f"'{R / 'parts/ground/tex/basalt'}', .9, (3., 3.)"), ('for g in (near, far): tri', "for g in (near, far) if len(S['T']) else (): tri")): assert src.count(a) == 1, a; src = src.replace(a, b)
    g = dict(__name__='glb', __file__=str(R / 'parts/crucifixo/glb.py')); exec(compile(src, 'glb.py', 'exec'), g); g['main']()
def roofs(H):
    """roofs, backs and party walls from the shared tool; the simple city's bodies then stand in the same planes and go. Not for the houses whose body is a neighbour's"""
    out = H / 'data/roofs.json'
    if not ROOFS: out.write_text('[]'); return 0      # the simple city's own backs and roofs stay
    subprocess.run(['uv', 'run', '-q', *(w for m in ('numpy', 'shapely', 'rasterio', 'pyproj') for w in ('--with', m)), 'python', 'parts/roofs/make.py', H.name, '--out', str(out)], cwd=R, check=True, stdout=subprocess.DEVNULL)
    L = [r for r in json.loads(out.read_text()) if r['id'].lstrip('wr') not in {*OTHERS, *map(str, PRATA)}]; out.write_text(json.dumps(L, separators=(',', ':'))); own = {f['id'].split('_')[0] for f in json.loads((H / 'data/houses.json').read_text())} - {*map(str, PRATA), *OTHERS}
    assert {r['id'].lstrip('wr') for r in L} == own, ('no roof for', own - {r['id'].lstrip('wr') for r in L})
    Z = np.load(H / 'cache/shell.npz'); np.savez_compressed(H / 'cache/shell.npz', T=Z['T'][:0], C=Z['C'][:0]); return len(L)
def things(H, z, own):
    """posts behind the west kerb and the terrace of the low yellow house (photo 503): [node, x, y, z, turn, lean]"""
    from shapely.geometry import LineString
    Z = np.load(H / 'cache/floors.npz'); lane = shapely.union_all(shapely.polygons(Z['T'][Z['M'] == 'sett'][:, :, :2].astype(float))).buffer(.01); r = np.random.default_rng(503); L = []
    put = lambda node, x, y, turn=0., lean=0.: L.append([node, round(float(x), 3), round(float(y), 3), round(z(x, y), 3), round(float(turn), 3), round(float(lean), 3)])
    for i, y in enumerate(np.arange(-192.2, -250, -2.)): put('post_green' if i % 7 in (2, 3, 5) else 'post_grey', lane.intersection(LineString([(135, y), (150, y)])).bounds[0] - .42, y, r.uniform(0, 6.28), r.uniform(.03, .07) if r.random() < .2 else 0)
    f = next(f for f in own if f['id'] == '100546821_DW'); a, b = np.array(f['a']), np.array(f['b'])
    for s in (6.2, 9.25, 12.3, 15.4):      # between the doors, two chairs each: our pavement is 1.3 m wide, the real one here 2
        x, y = a + (b - a) * s / np.linalg.norm(b - a); x += .47; put('cafe_table', x, y, r.uniform(-.06, .06)); [put('cafe_chair', x + r.uniform(-.03, .05), y + d * .56, (0 if d > 0 else np.pi) + r.uniform(-.25, .25)) for d in (1, -1)]
    return L
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    F, G, rows = C.feet(), white(*simple.ground()), json.loads((W / 'data/list.json').read_text())
    for k, x in PRATA.items(): g, *r = F[f'w{k}']; F[f'w{k}'] = (g.intersection(box(x, -1e3, 1e3, 1e3)), *r); X.CUT[k] = 1e3
    for key, P in PLACES.items():
        o, foot, S, K = X.make(key, P, F, G, rows); H = R / 'parts' / key; own = json.loads((H / 'data/houses.json').read_text())
        tree = shapely.STRtree(shapely.polygons(S[:, :, :2]))
        def z(x, y):      # height of our floor, or None where a neighbour has the ground
            p = shapely.Point(x, y); i = tree.nearest(p)
            if tree.geometries[i].distance(p) > 1.5: return None
            a, b, c = S[i]; k = np.linalg.solve(np.array([b[:2] - a[:2], c[:2] - a[:2]]).T, np.array(p.coords[0]) - a[:2]); return float(a[2] + k @ [b[2] - a[2], c[2] - a[2]])
        for f in rows:
            if OTHERS.get(f['id'].split('_')[0]) != key: continue
            a, b = np.array(f['a']), np.array(f['b']); d = (b - a) / np.linalg.norm(b - a); got = [z(*(a + (b - a) * t + np.array([d[1], -d[0]]) * .4)) for t in (.03, .27, .5, .73, .97)]; f = {**f, 'z': [round(v if v is not None else w + .13, 2) for v, w in zip(got, f['z'])]}; f['id'].startswith('97476164') or f.update(bare=True); print(f['id'], 'foot', f['z'], 'base', f['base'], 'on ours', [v is not None for v in got]); own.append(f)
        (H / 'data/houses.json').write_text(json.dumps(own, ensure_ascii=False, separators=(',', ':')))
        print(key, roofs(H), 'roofs'); glb(H)
        if key == 'douradores_north': p = H / 'place.json'; p.write_text(json.dumps({**json.loads(p.read_text()), 'files': ['props/douradores']}, ensure_ascii=False))
        key == 'douradores_north' and (H / 'data/things.json').write_text(json.dumps(things(H, z, own)))
        x0, y0, x1, y1 = o.bounds; s = 10; im = Image.new('RGB', (int((x1 - x0 + 4) * s), int((y1 - y0 + 4) * s)), 'white'); d = ImageDraw.Draw(im); q = lambda p: [((x - x0 + 2) * s, (y1 + 2 - y) * s) for x, y, *_ in p]; Z = np.load(H / 'cache/floors.npz'); col = dict(asphalt='#5a5a60', sett='#8a8078', cubes='#d8d0c0')
        for t, m in zip(Z['T'], Z['M']): d.polygon(q(t), fill=col.get(str(m), '#a09a90'))
        [d.polygon(q(X.largest(g).exterior.coords), fill='#ead0a8', outline='#604020') for g in foot.values() if not g.is_empty]; d.line(q([*o.exterior.coords]), fill='red', width=3); im.save(H / 'cache/plan.png'); print(key, {str(k): int((Z['M'] == k).sum()) for k in np.unique(Z['M'])}, 'bounds', [round(v, 1) for v in o.bounds])
    subprocess.run(['uv', 'run', '-q', '--with', 'shapely', 'python', 'parts/douradores/join.py'], cwd=R, check=True)
