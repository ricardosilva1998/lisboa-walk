# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua da Conceição and Rua de São Nicolau, two places each: west of Rua Augusta (parts/conceicao_west, nicolau_west) and Rua da Prata to Rua dos Fanqueiros (conceicao_east, nicolau_east). No Blender, half a minute; first houses.py:
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/conceicao/build.py
cross.py makes each piece; here: which pieces, asphalt under the tracks, the rails of line 28 (parts/vehicles/lines.json), zebra crossings."""
import json, pathlib, sys; import numpy as np, shapely; from shapely.geometry import Polygon, box
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True; import cross as X
C, lines = X.C, X.lines
C.KIND = {**C.KIND, 'tram': 'asphalt', 'tram_up': 'asphalt'}      # asphalt between the rails (photos 583, 607, 691)
side = lambda x, s: Polygon([(x - 9.6, -1000), (x + 9.6, 0), (s * 1e4, 0), (s * 1e4, -1000)])      # city/'s own floor ends 22.8 m beside the middle of Rua Augusta (x 28.92 at y -500) and Rua da Prata (101.17); both lean
WEST, EAST, MIDDLE = side(6.12, -1), side(123.97, 1), side(51.72, 1)
EDGE = -597      # up to the south house walls (y -594 to -596), agreed with Praça do Comércio 23 December; west of x -52.4 its outline ends ours at -592.6
def bend(T):
    """South of y -540 city/'s own floor runs over into the simple city's ground within 6 m (settle() in app/town.js). Our ground does the same, from city/'s height to the simple city's: metres to add"""
    A = json.loads((R / 'city/data/rua-augusta.json').read_text()); (ax, ay), (bx, by) = A['axis']; x, y = T[:, :, 0], T[:, :, 1]; w = x - (ax + (bx - ax) * (y - ay) / (by - ay)); over = 72.25      # over: Rua da Prata's middle east of Augusta's
    out = np.maximum(0, np.minimum(np.maximum(w - (over - 10), -540 - y), np.maximum(w - (over + 16.8), -540 - y))); foot = np.interp(x, (40, 51, 56, 62, 70, 78, 85, 90, 97, 107, 110, 115, 117, 120, 123), (-5.23, -5.19, -5.17, -5.15, -5.12, -5.13, -5.14, -5.16, -5.19, -5.17, -5.13, -5.06, -5.03, -4.98, -4.94))      # the simple city's pavement along y -540
    return (A['slope'] * (y + 101.4) - (foot + .0119 * (y + 540))) * (1 - np.clip(out / 6, 0, 1))
PLACES = dict(
    conceicao_west=dict(name='Rua da Conceição', add='addConceicaoWest', edge=WEST, others=['crucifixo', 'comercio', 'municipio'], ground=[(-92, -505.5, 7, -493.2), (-49.4, -504, -36.3, -464.9), (-51.4, -580, -36.6, -503), (-105, -547.6, 7, -535.5), (-10.7, -500, -3.4, -480.2)], houses=[1396208, 97035333, 97035249, 97035303, 689733363, 689733365, 689733352, 97035225, 97035290, 97035269, 97035314, 97035315], only=[97779153, 19291170], skip=['97779153_CN', '19291170_CN']),
    conceicao_east=dict(name='Rua da Conceição, east', add='addConceicaoEast', edge=EAST, others=['fanqueiros'], ground=[(120, -507.6, 156.9, -497), (136, -500, 143, -479.9), (120, -550.3, 157, -539.5), (127, -527, 134, -521)], houses=[97476163, 96319736, 96319712, 96319665, 96319782, 96319795, 96319794, 96319751, 96315945, 96315912], only=[96319770], skip=['96315945_PE', '96315945_JS']),
    juliao_middle=dict(name='Rua de São Julião', add='addJuliaoMiddle', edge=MIDDLE, others=['conceicao_east'], ground=[(49, -549, 125, -540), (92.8, -575, 107.4, -540)], houses=[], only=[97035245, 97035219, 97035239, 96319674, 1396217, 96315945], skip=['1396217_CN'], bend=bend),
    nicolau_west=dict(name='Rua de São Nicolau', add='addNicolauWest', edge=WEST, others=['crucifixo'], ground=[(-73, -424.8, 9, -413.5), (-49, -448, -34.8, -395.8), (-10, -440, -1.8, -402.6)], houses=[97032409, 102305385, 431591515, 97035252, 689733368, 689733369, 689733358]),
    nicolau_east=dict(name='Rua de São Nicolau, east', add='addNicolauEast', edge=EAST, others=['fanqueiros'], ground=[(120, -427, 161, -416.5), (143.5, -427, 161, -409), (136.8, -448.4, 144.2, -400.7)], houses=[97476160, 97476165, 97476158]),
    rua_comercio_west=dict(name='Rua do Comércio', add='addRuaComercioWest', edge=WEST, others=['comercio', 'municipio', 'conceicao_west'], ground=[(-95, EDGE, 7, -578.6), (-52.6, -607, -37.9, -578.6)], houses=[97779153, 19291170, 96313040], skip=['97779153_JS', '97779153_ÁW', '19291170_JS', '19291170_ÁE']),
    rua_comercio_east=dict(name='Rua do Comércio, east', add='addRuaComercioEast', edge=MIDDLE, others=['comercio', 'fanqueiros', 'conceicao_east', 'juliao_middle'], ground=[(45, EDGE, 157.1, -580.5), (93.3, -608, 106.7, -575)], houses=[96315942, 96315922, 96315924, 1449964596, 1396217, 96313041, 96313036, 96313061, 96315897, 96315903, 96315954], skip=['1396217_JS', '1396217_PW']))
PRATA = dict(juliao_middle=(93, -575, 107, -540), rua_comercio_east=(93, -608, 107, -575))
ZEBRA = dict(conceicao=[(-52, None), (-34, None), (133.4, None), (145.6, None)], rua_comercio=[(-35, -586.7), (90.5, -588), (109.5, -588.7)])      # x of the middle, y of the middle (none: between the tracks); six bars (photos 607, 583, 730; praca-do-comercio 1083, 1090)
L = json.loads((R / 'parts/vehicles/lines.json').read_text())['lines']; tracks, prata = {'ways': [{'tags': {'railway': 'tram'}, 'p': [q[:2] for q in L[k]['points'] if -120 < q[0] < 200 and -520 < q[1] < -480]} for k in ('28_west', '28_east')]}, {'ways': [{'tags': {'railway': 'tram'}, 'p': [q[:2] for q in L['25']['points'] if 95 < q[0] < 108 and -625 < q[1] < -530]}]}; middle = lambda x: np.mean([np.interp(x, *np.array(sorted(w['p'])).T) for w in tracks['ways']])
kerbs, now = lines.kerbs, {}
lost = []      # kerb stones left out
def laid(S, K, add, street):
    walk = shapely.union_all(shapely.polygons(S[K == 'cubes'][:, :, :2])).buffer(.02); shapely.prepare(walk); held = []
    kerbs(S, K, lambda t, m, u: held.append((np.asarray(t), m, np.asarray(u))), street)
    for (t, m, u), (t2, _, u2) in zip(held[::2], held[1::2]):      # each line: tops (two triangles a stone), then fronts. At round corners the map has slivers of road under the pavement; stones laid along them ended on the road
        n = len(t) // 2; p = t.reshape(n, 6, 3)[:, :, :2]; ok = shapely.contains_xy(walk, p.mean(1)) & (shapely.distance(walk, shapely.points(p)).max(1) < .1); lost.append((~ok).sum()); add(t[np.repeat(ok, 2)], m, u[np.repeat(ok, 2)]); add(t2[np.tile(ok, 2)], m, u2[np.tile(ok, 2)])
    if now['key'].startswith('conceicao'): lines.rails(now['o'], street, tracks, add)
    if now['key'] in PRATA: lines.rails(box(*PRATA[now['key']]), street, prata, add)      # tram 25, on from city/'s track
    for x, m in ZEBRA.get(now['key'].rpartition('_')[0], []):
        for k in range(6): y = (m or middle(x)) - 2.5 + k; P, s = lines.even([(x - 1.6, y), (x + 1.6, y)], .8); add(*(lambda t, u: (t, 'white', u))(*lines.ribbon(P, s, -.25, .25, street, lines.LIFT)))
lines.kerbs = laid
UP, FIX = 5.8, 7.45      # contact wire over the rail and hooks on the walls, as in city/road.js, which has the wires from x 8 to 150; Fanqueiros from 157
WIRES = dict(conceicao_west=(-92, 8.05, np.arange(-87, -1, 11.5)), conceicao_east=(149.95, 156.95, [153.5]))
def tube(p, q, r):
    p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); u = np.cross(d, (0, 0, 1.) if abs(d[2]) < .99 else (1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); c = [r * (np.cos(a) * u + np.sin(a) * v) for a in np.arange(3) * 2 * np.pi / 3]
    return [t for i in range(3) for a, b in [(c[i], c[(i + 1) % 3])] for t in ((p + a, q + a, q + b), (p + a, q + b, p + b))]
def wires(S, fronts, x0, x1, spans):
    road, T = lines.Height(S), []; far = S[:, :, 0].max() - .1; top = lambda x, y: float(road((min(x, far), y))[0]) + UP; Q = [np.array(sorted(w['p'])) for w in tracks['ways']]; at = lambda q, x: (x, float(np.interp(x, *q.T)))
    for q in Q:
        X_ = np.linspace(x0, x1, max(3, round((x1 - x0) / 4)))
        for a, b in zip(X_, X_[1:]): T += tube((*at(q, a), top(*at(q, a))), (*at(q, b), top(*at(q, b))), .012)
    hooks = {'N': [], 'S': []}      # on the piers between two windows
    for f in fronts:
        a, b = np.array(f['a']), np.array(f['b']); L = np.linalg.norm(b - a); u = (b - a) / L
        if abs(u[1]) > .2: continue
        B = sorted(f['bays']); hooks['N' if u[0] > 0 else 'S'] += [(*(a + u * (s + t) / 2 + np.array((u[1], -u[0])) * .04), f['base'] + FIX) for s, t in zip(B, B[1:])]
    n = 0
    for k, x in enumerate(spans):      # every second one askew
        lean = (0, 2.5, 0, -2.5)[k % 4]; a, b = (min(hooks[s], key=lambda p: abs(p[0] - x - e)) for s, e in (('N', -lean), ('S', lean)))
        if abs(a[0] - b[0]) > 9: continue
        P = [a]
        for q in sorted(Q, key=lambda q: -at(q, x)[1]): xx = a[0] + (b[0] - a[0]) * (a[1] - at(q, x)[1]) / (a[1] - b[1]); y = at(q, xx)[1]; P.append((xx, y, top(xx, y) + .42)); T += tube(P[-1], (xx, y, top(xx, y)), .014)
        for p, q in zip(P + [b], (P + [b])[1:]): T += tube(p, q, .009)
        for p, q in ((a, P[1]), (b, P[-1])): d = (np.array(q) - p) / np.linalg.norm(np.array(q) - p); T += tube(np.array(p) - d * .05, np.array(p) + d * .04, .09) + tube(np.array(p) + d, np.array(p) + d * 1.2, .035)      # wall plate, insulator
        n += 1
    print('wires', len(T), 'triangles,', n, 'cross wires'); return np.array(T)
sys.path.insert(0, str(R / 'parts/ground')); import strips      # bands in the pavement, by the ground session: (x0, y0, x1, y1, width), pavement on the left of the way
north, south = (lambda y, x0, x1, w: (x0, round(y - .0157 * x0, 3), x1, round(y - .0157 * x1, 3), w)), (lambda y, x0, x1, w: (x1, round(y - .0157 * x1, 3), x0, round(y - .0157 * x0, 3), w))
KEYS = dict(conceicao_west=[north(-496.90, -72, -51, 1.15), north(-496.90, -35.5, -12, 1.3), north(-496.90, -2.5, 6, 1.05), south(-503.51, -90, -51, 1.55), south(-503.51, -35.5, 6, 1.12)], conceicao_east=[north(-496.90, 125, 135, 1.15), north(-496.90, 144, 156, 1.05), south(-503.51, 125, 154, 1.2)])      # photos 583, 607
KERB = {g: (lambda y, g=g: -40.79 + .01939 * (y + 200) + 6.5 * (g > 0)) for g in (-1, 1)}      # Rua Áurea's kerbs, west and east (parts/aurea_south/NOTES.md)
KEYS['conceicao_west'] += [(KERB[-1](-492), -492, KERB[-1](-464.9), -464.9, 3.0), (KERB[1](-464.9), -464.9, KERB[1](-492), -492, 3.0)]      # up to the corner: photo 675 (east side; west alike)
def join_keys(H):      # Áurea's two bands lie on the northern half's pattern, so that it runs on over the border
    f = H / 'cache/floors.npz'; Z = dict(np.load(f)); T = Z['T']; m = T.mean(1); k = np.flatnonzero((Z['M'] == 'key') & (m[:, 0] > -50) & (m[:, 0] < -36) & (m[:, 1] > -492.1)); g = np.where(m[k, 0] < -43, -1, 1)
    assert len(k); x, y = T[k][:, :, 0], T[k][:, :, 1]; edge = -40.79 + .01939 * (y + 200) + 6.5 * (g > 0)[:, None]; Z['uv'][k] = np.stack([g[:, None] * (x - edge) / 3, y / 2.4], -1); np.savez_compressed(f, **Z)
GUTTERS = {k: [f(y, a, b, .5) for a, b in x for f, y in ((north, -417.55), (south, -421.75))] for k, x in dict(nicolau_west=[(-72, -48.5), (-35, -9.5), (-2, 7)], nicolau_east=[(126, 137), (144, 158)]).items()}      # photo 928: 2 m from the fronts
def again(key):      # the two .glb once more, with the wires in the shell and the bands in the pavement
    C.H = R / 'parts' / key; src = strips.source((R / 'parts/crucifixo/glb.py').read_text()).replace('crucifixo_', key + '_'); g = dict(__name__='glb', __file__=str(R / 'parts/crucifixo/glb.py')); exec(compile(src, 'glb.py', 'exec'), g); strips.kinds(g); g['main']()
def high_sill(H):      # the pavement of Rua da Prata goes on under this corner house and climbs to the north (city/main.js): its café floor lay up to 9 cm under it. All sills 11 cm up
    f = H / 'data/houses.json'; d = json.loads(f.read_text())
    for h in d:
        if h['id'] == '97035239_JN': h['z'] = [round(v + .11, 2) for v in h['z']]
    f.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
if __name__ == '__main__':
    F, G, rows = C.feet(), X.simple.ground(), json.loads((W / 'data/list.json').read_text()); F |= {f'w{k}': F.pop(f'r{k}') for k in (1396208, 1396217, 19291170)}
    from PIL import Image, ImageDraw
    for key, P in PLACES.items():
        if sys.argv[1:] and key not in sys.argv[1:]: continue      # only some places: python build.py rua_comercio_east
        now['key'] = key; now['o'] = box(P['ground'][0][0], -520, 156.9, -480).intersection(P['edge']); o, foot, S, K = X.make(key, P, F, G, rows); H = R / 'parts' / key
        if key in {**KEYS, **GUTTERS}: strips.put(H, KEYS.get(key, ()), GUTTERS.get(key, ()))
        if key == 'conceicao_west': join_keys(H)
        if key == 'juliao_middle': high_sill(H)
        if key in GUTTERS: again(key)
        if key in WIRES:
            near = [f for q in ('crucifixo', 'fanqueiros') for f in json.loads((R / f'parts/{q}/data/houses.json').read_text()) if -510 < f['a'][1] < -494 and -510 < f['b'][1] < -494]
            t = wires(S, json.loads((H / 'data/houses.json').read_text()) + near, *WIRES[key]); Z = np.load(H / 'cache/shell.npz'); np.savez_compressed(H / 'cache/shell.npz', T=np.concatenate([Z['T'], t]).astype('f4'), C=np.concatenate([Z['C'], np.full((len(t), 3), .015)]).astype('f4')); again(key)
        (H / 'near.js').write_text(f"// made by parts/conceicao/build.py\n// for the packer (street.js puts the names together): load('{key}/floor.glb') load('{key}/part.glb') './data/houses.json' './data/walls.json' './data/roofs.json'\nimport {{ street }} from '../conceicao/street.js';\nexport const {P['add']} = street('{key}');\n")
        x0, y0, x1, y1 = o.bounds; s = 12; im = Image.new('RGB', (int((x1 - x0 + 4) * s), int((y1 - y0 + 4) * s)), 'white'); d = ImageDraw.Draw(im); q = lambda p: [((x - x0 + 2) * s, (y1 + 2 - y) * s) for x, y, *_ in p]; Z = np.load(H / 'cache/floors.npz'); col = dict(asphalt='#5a5a60', sett='#8a8078', cubes='#d8d0c0', white='#fff', steel='#3030c0', groove='#222', key='#605850', gutter='#303848')
        for t, m in zip(Z['T'], Z['M']): d.polygon(q(t), fill=col.get(m, '#a09a90'))
        [d.polygon(q(X.largest(g).exterior.coords), fill='#ead0a8', outline='#604020') for g in foot.values() if not g.is_empty]; d.line(q(o.exterior.coords), fill='red', width=3); im.save(H / 'cache/plan.png'); print(key, {k: int((Z['M'] == k).sum()) for k in np.unique(Z['M'])})
print('kerb stones left out', sum(lost)); assert sys.argv[1:] or 0 < sum(lost) < 80      # 25 on 23 December: none means the filter is dead, many that it eats kerbs
