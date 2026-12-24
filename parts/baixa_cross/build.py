# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua de Santa Justa and Rua da Vitória between Rua Áurea and Rua Augusta, Rua da Assunção (ground only) on both sides of the finished middle: four places, parts/cross_*. No Blender, half a minute:
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/baixa_cross/build.py      (first houses.py, when the list changes)
Floor: the simple city's own surface cut along our outline (Crucifixo's clip), so the border has no step. Houses: data/houses.json, feet set on this floor. Backs and roofs: the simple city's own bodies."""
import json, math, pathlib, sys, types; import numpy as np, shapely
from shapely.geometry import Polygon, box; from shapely.ops import unary_union
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True
st = types.ModuleType('study'); st.HERE, st.ROOT, st.X0, st.X1, st.Y0, st.Y1 = W, R, -110, 200, -400, -150; st.CITY = W / 'cache/site2200'; sys.modules['study'] = st      # what the shared tools want to know: which piece of the map
sys.path[:0] = [str(R / 'parts/crucifixo'), str(R / 'parts/alfama')]; sys.path.insert(0, str(W)); import place as C, simple, lines, vitoria_church
from rim import rim
PLACES = dict(      # ours: streets, crossings and the stretch of the long streets beside our corner houses. City/'s own floor with its ramps ends at the edge x
    cross_justa=dict(name='Rua de Santa Justa', add='addCrossJusta', edge=(-1e3, 12.3), others=['aurea', 'sapateiros', 'carmo_streets', 'lift'], ground=[(-44, -198, -30.4, -179.4), (-30.7, -182.9, 12.3, -172.8), (-5, -196.4, 2.9, -182)], houses=[96321722, 97475358, 97475333, 97475336]),
    cross_vitoria=dict(name='Rua da Vitória', add='addCrossVitoria', edge=(-1e3, 9.2), others=['crucifixo'], ground=[(-73.2, -344, 9.2, -333.2), (-47.2, -361.3, -33.2, -307), (-8.2, -360, 0, -321.8)], houses=[97035262, 97035263, 332164340, 97035306, 97032430, 523390370, 523390371, 431591517, 97035328]),
    # ground only: every free house there is a corner house of a long street, built by that street's team
    cross_assuncao=dict(name='Rua da Assunção', add='addCrossAssuncao', edge=(-1e3, 10.7), others=['crucifixo', 'carmo_streets'], ground=[(-69.4, -262.6, -32, -253.5), (-32.4, -263.2, -5.9, -253.5), (-6.4, -263.2, 10.7, -254.1)], houses=[]),
    cross_assuncao_east=dict(name='Rua da Assunção', add='addCrossAssuncaoEast', edge=(128.7, 1e3), others=['fanqueiros'], ground=[(128.7, -265.5, 140.5, -256), (140, -265.5, 146.5, -256.5), (146, -266, 160.4, -256.5)], houses=[]))
CHURCH = 97035328      # its front is vitoria_church.py, not a row front; its body stays below the gable
FILES = {'cross_justa': ['ground/kerb', 'ground/basalt', 'ground/rail', 'props/cafe_baixa'], 'cross_assuncao': ['ground/kerb', 'ground/basalt', 'ground/rail'], 'cross_vitoria': ['trees_lamps/cross_mouth', 'props/cafe_baixa']}      # what the page also loads, for the public files
ALSO = {'cross_vitoria': ", { file: 'trees_lamps/cross_mouth.glb', posts: " + json.dumps([[-33.2, -335, .15, -2.95, -.2], [-33.4, -342.4, .15, -2.95, -.2], [-46.4, -335, .15, -2.72, .1], [-46.6, -342.4, .15, -2.72, .1], *[[-32.8, y, .08, -2.95, -1.9] for y in (-336.67, -337.83, -339, -340.17, -341.33)]]) + ' }'}      # walk lights and iron posts at Rua do Ouro
CUT = {97035306: 13.2}      # east of this x the house stands in city/
# metres from a on the front: wall lanterns at the corners of Rua do Ouro and between the houses (photos 831, 813, 962)
LAMPS = dict(cross_vitoria=[('97035262_VN', 9.85), ('97035263_VN', .35), ('97035263_VN', 12.65), ('97032430_VS', .35), ('523390370_VS', 12.65), ('523390370_VS', .35)], cross_justa=[('97475358_JS', 12.75), ('97475358_JS', .35), ('97475333_JS', .35), ('97475336_JS', 12.55)])
# parasols; each has a table to the north and one to the south of it. Vitória: 1.6 m free at the houses, 4.7 m in the south (photo 831). Santa Justa: only on our own ground (photo 962)
CAFE = dict(cross_vitoria=(('parasol_blue', 'table_checked', 'chair_dark_red'), [(x, -337.2) for x in (-29, -25, -21, -17, -13)]), cross_justa=(('parasol_white', 'table_black', 'chair_black'), [(10.2, -176), (-13, -176), (-17, -176)]))      # on the north side: the middle line -177.9 stays free (tools/waysout.mjs)
ZEBRA = dict(cross_vitoria=(-43.4, -37, -340.8, -336.8))      # over Rua do Ouro (photos 813, 311)
def things(key, z, fr):      # lanterns 5.6 m up, over a balcony along the whole floor 6.4; [piece, x, y, z, turn], turn counted from above against the clock; a chair at 0 looks south
    out, r = [], np.random.default_rng(9)
    for i, m in LAMPS.get(key, []):
        f = next(f for f in fr if f['id'] == i); (ax, ay), (bx, by) = f['a'], f['b']; L = math.dist(f['a'], f['b']); x, y = ax + (bx - ax) * m / L, ay + (by - ay) * m / L; out.append(['lamp', x, y, z(x + (by - ay) / L * .4, y - (bx - ax) / L * .4) + (6.4 if 'c' in f['floors'][0][2:3] else 5.6), math.atan2(ax - bx, by - ay)])
    (parasol, table, chair), spots = CAFE.get(key, ((0, 0, 0), []))
    for x, y in spots:
        out.append([parasol, x, y, z(x, y), 0.])
        for s in (-1, 1):
            v = y + s; out.append([table, x, v, z(x, v), r.uniform(-.06, .06)])
            for e in (-1, 1): u, w = x + e * r.uniform(.6, .72), v + r.uniform(-.06, .06); out.append([chair, u, w, z(u, w), -e * math.pi / 2 + r.uniform(-.25, .25)])
    return [[k, *(round(float(a), 3) for a in v)] for k, *v in out]
MIDDLE = json.loads((st.CITY / 'far/data/houses.json').read_text())['houses']
def largest(g): return max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
SEATLESS = {'cross_assuncao_east': 'Rua dos Douradores'}      # crossings whose full() would add nothing: no houses and nothing in LISTS of parts/ground/baixa.js (cross_assuncao has loose stones there)
def seatless(text, key, add): return text.replace(f"export const {add} = cross('{key}');\n", f"const make = cross('{key}');\nexport const {add} = async (scene, kit) => {{ const up = await make(scene, kit); return {{ ground: up.ground, walls: up.walls, posts: up.posts, update: eye => up.update(eye), dispose: () => up.dispose() }}; }};      // no full(): the finished ground stands from the start and there are no houses, so this crossing leaves its seat among the two places in full to a street ({SEATLESS[key]}, 24 December)\n")
def names(key):      # publish/build.py finds a place's files only by names in its own near.js; ours are read by the shared cross.js (24 December: it stopped at all four). Check: pack.check.py
    return "// for the packer: load('" + key + "/floor.glb') load('" + key + "/part.glb') " + ' '.join(f"'./data/{f}.json'" for f in ('houses', 'walls', 'roofs', 'things') if (R / f'parts/{key}/data/{f}.json').exists())

def make(key, P, F, G, rows):
    H = R / 'parts' / key; (H / 'data').mkdir(parents=True, exist_ok=True); (H / 'cache').mkdir(exist_ok=True); foot = {k: F[f'w{k}'][0].intersection(box(-1e3, -1e3, CUT.get(k, 1e3), 1e3)) for k in P['houses']}
    others = unary_union([Polygon(json.loads(p.read_text())['outline']).buffer(0) for q in P['others'] if (p := R / f'parts/{q}/place.json').exists()]); solid = unary_union([g for g, *_ in F.values() if not g.is_empty])
    o = unary_union([box(*q) for q in P['ground']] + [g.buffer(.05) for g in foot.values()]).intersection(box(P['edge'][0], -1e3, P['edge'][1], 1e3)).difference(others.buffer(.02, join_style='mitre')).difference(solid.difference(unary_union(list(foot.values()))).buffer(-.3))
    o = largest(o.buffer(-.4, join_style='mitre').buffer(.4, join_style='mitre')); o = Polygon(o.exterior).simplify(.05); away = [k for k in P['houses'] if not o.contains(shapely.Point(F[f'w{k}'][1].reshape(-1, 3)[:, :2].mean(0)))]
    mid = {k: MIDDLE[f'w{k}'][:2] for k in P['houses'] if f'w{k}' in MIDDLE}; hide = [largest(F[f'w{k}'][0].intersection(box(-1e3, -1e3, max(CUT.get(k, 1e3), mid[k][0] + .8 if k in mid else -1e3), 1e3)).buffer(-.2)).simplify(.1) for k in away]      # the simple city drops a house only as a whole, by its middle (far/tiles.js, siftHouses): a cut one has to reach it, else both stand there (97035306, 24 December)
    double = [k for k, m in mid.items() if not any(g.contains(shapely.Point(m)) for g in (o, *hide))]; assert not double, f'{key}: the simple city keeps its own house too: {double}'
    extra = [k for k, m in MIDDLE.items() if k[1:] not in map(str, P['houses']) and any(g.contains(shapely.Point(m[:2])) for g in hide)]; assert not extra, f'{key}: hides houses that are not ours: {extra}'      # the convex form took the neighbour 97035281 away and left its side open (Ground, 24 December)
    (H / 'place.json').write_text(json.dumps(dict(name=P['name'], add=P['add'], outline=[[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]], hide=[[[round(x, 1), round(y, 1)] for x, y in g.exterior.coords[:-1]] for g in hide], files=FILES.get(key, []), noCars=[]), ensure_ascii=False) + '\n')
    T, K = C.clip(o, *G); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lie = np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9; down = lie & (n[:, 2] < 0); T[down] = T[down][:, ::-1]
    S, Q = C.split(T[lie], K[lie])
    g_ = np.array([C.KIND[k] for k in Q], 'U8'); g_[(g_ == 'sett') & (S[:, :, 0].mean(1) < -28)] = 'asphalt';      # Rua Áurea is asphalt (baixa-grid.md, 5); the map changes in the crossing
    out, mat, uv = [S, T[~lie]], [g_, np.full((~lie).sum(), 'kerb')], [S[:, :, :2], np.stack([T[~lie][:, :, 0] + T[~lie][:, :, 1], T[~lie][:, :, 2]], -1)]
    def add(t, m, u): t, u = np.asarray(t, float), np.asarray(u, float); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] < -1e-9; t[n], u[n] = t[n][:, ::-1], u[n][:, ::-1]; out.append(t); mat.append(np.full(len(t), m)); uv.append(u)
    street = lines.Height(S); lines.kerbs(S, np.where(g_ == 'asphalt', 'sett', g_), add, street)
    t, k_ = rim(o, *C.skirt(o, G)); k_ = np.where((k_ == 'sett') & (t[:, :, 0].mean(1) < -28), 'asphalt', k_).astype('U8'); out.append(t); mat.append(k_); uv.append(t[:, :, :2])      # closes the 2 cm slit to the neighbour's floor
    if key == 'cross_justa':      # the lane to the north: its floor bends up to the city's pavement at the border (meet() in parts/sapateiros/near.js), up to 8.6 cm over ours, and one saw through between them (review, 24 December): an upright stone edge
        X, hi = np.array(json.loads((H / 'data/lane_edge.json').read_text())).T; lo = street(np.stack([X, np.full(len(X), -182.76)], 1))      # hi: the neighbour's edge measured in the page (cache/pts.mjs); measure again when the simple city changes
        up = float(np.nanmax(hi - lo)); print('edge to Sapateiros: up to', round(up, 3), 'm over ours'); assert .03 < up < .1, 'lane_edge.json does not fit our floor'
        for x0, x1, a0, a1, b0, b1 in zip(X, X[1:], lo, lo[1:], hi, hi[1:]):
            if np.isfinite([a0, a1, b0, b1]).all() and max(b0 - a0, b1 - a1) > .005: P_ = np.array([(x0, -182.702, min(a0, a1) - .03), (x1, -182.702, min(a0, a1) - .03), (x1, -182.702, max(b1, a1 - .02)), (x0, -182.702, max(b0, a0 - .02))]); add(P_[[[0, 1, 2], [0, 2, 3]]], 'kerb', P_[[[0, 1, 2], [0, 2, 3]]][:, :, [0, 2]])
    x, y = S[:, :, 0].mean(1), S[:, :, 1].mean(1); g_[(g_ == 'cubes') & (key == 'cross_vitoria') & (x > -33.3) & (y > -344.1) & (y < -333.6)] = 'slab'      # Rua da Vitória from Rua Áurea to Rua Augusta: large pale slabs (photos 831, 779)
    if key in ZEBRA:
        x0, x1, y0, y1 = ZEBRA[key]
        for x in np.arange(x0 + .25, x1 - .2, 1.): q_, s_ = lines.even([(x, y0), (x, y1)], .8); add(*(lambda t, u: (t, 'white', u))(*lines.ribbon(q_, s_, -.25, .25, street, lines.LIFT)))
    M = np.concatenate(mat); np.savez_compressed(H / 'cache/floors.npz', T=np.concatenate(out).astype('f4'), M=M, uv=(np.concatenate(uv)/np.array([C.SIZE[k] for k in M])[:, None, None]).astype('f4'))
    # houses: feet on our floor, both fronts of a house moved alike
    tree = shapely.STRtree(shapely.polygons(S[:, :, :2]))
    def z(x, y):
        p = shapely.Point(x, y); i = tree.nearest(p); assert tree.geometries[i].distance(p) < 4.5, f'{key}: no floor at {x:.1f}, {y:.1f}'; x, y = shapely.shortest_line(tree.geometries[i], p).coords[0];      # beside city/'s ramp: the height of our edge
        a, b, c = S[i]; k = np.linalg.solve(np.array([b[:2] - a[:2], c[:2] - a[:2]]).T, np.array([x, y]) - a[:2]); return float(a[2] + k @ [b[2] - a[2], c[2] - a[2]])
    fr = [json.loads(json.dumps(f)) for f in rows if int(f['id'].split('_')[0]) in P['houses']]; walls, ST, SC = [], [], []; roofed = {int(r['id'][1:]) for r in json.loads((H / 'data/roofs.json').read_text())} if (H / 'data/roofs.json').exists() else set()      # these bring walls and roof of their own (parts/roofs)
    for k in P['houses']:
        mine = [f for f in fr if f['id'].startswith(f'{k}_')]; old = np.mean([v for f in mine for v in f['z']])
        for f in mine: (ax, ay), (bx, by) = f['a'], f['b']; L = math.dist(f['a'], f['b']); q = ((by - ay)/L, -(bx - ax)/L); f['z'] = [round(z(ax + (bx - ax)*t + q[0]*.4, ay + (by - ay)*t + q[1]*.4), 2) for t in (.03, .27, .5, .73, .97)]
        lift = np.mean([v for f in mine for v in f['z']]) - old; print(k, 'fronts', len(mine), 'lifted', round(float(lift), 2), 'slope', [round(max(f['z']) - min(f['z']), 2) for f in mine])
        for f in mine: f['base'] = round(f['base'] + lift, 2)
        t, kind = F[f'w{k}'][1:3]; ring = np.array(shapely.geometry.polygon.orient(largest(foot[k]).simplify(.15)).exterior.coords); w = t[kind == 0].reshape(-1, 3); walls += [[*(round(float(v), 2) for v in (*b, *a)), round(float(w[:, 2].min()) - 1, 1), round(float(w[:, 2].max()), 1)] for a, b in zip(ring, ring[1:])]
        if k in CUT or k in roofed: continue      # its back belongs to the half in city/
        keep = np.ones(len(t), bool)
        for f in mine: a, b = np.array(f['a']), np.array(f['b']); L = np.hypot(*(b - a)); d = (b - a)/L; q, s = (t[:, :, :2] - a) @ [d[1], -d[0]], (t[:, :, :2] - a) @ d; keep &= ~((np.abs(q) < .7).all(1) & (kind == 0) & (s.mean(1) > -.5) & (s.mean(1) < L + .5))
        t = t.copy(); t[:, :, 2] -= .9; low = 11.3 if k == CHURCH else 1e3; t[:, :, 2] = np.where(t[:, :, 2] > low, low + (t[:, :, 2] - low)*.3, t[:, :, 2]); c = [(int(mine[0]['plaster'][i:i + 2], 16)/255)**2.2*.9 for i in (0, 2, 4)]; ST.append(t[keep]); SC.append(np.where((kind == 1)[:, None], (.33, .125, .07), np.where((kind == 2)[:, None], (.38, .36, .33), c))[keep])
    for f in [f for f in fr if f['id'].startswith(f'{CHURCH}_')]: t, c = vitoria_church.front(f['a'], f['b'], f['z'][2]); ST.append(t); SC.append(c); fr.remove(f)
    if key in CAFE: (H / 'data/things.json').write_text(json.dumps(things(key, z, fr), separators=(',', ':')))
    np.savez_compressed(H / 'cache/shell.npz', T=np.concatenate(ST or [np.zeros((0, 3, 3))]).astype('f4'), C=np.concatenate(SC or [np.zeros((0, 3))]).astype('f4')); (H / 'data/walls.json').write_text(json.dumps(walls, separators=(',', ':'))); (H / 'data/houses.json').write_text(json.dumps(fr, ensure_ascii=False, separators=(',', ':')))
    C.H = H; C.SIZE['slab'] = 4.8; src = (R / 'parts/baixa_cross/glb.py').read_text().replace('crucifixo_', key + '_'); src = src if ST else src.replace('for g in (near, far): tri', 'for g in (): tri'); g = dict(__name__='glb', __file__=str(R / 'parts/crucifixo/glb.py')); src = src.replace("'face', 'step')", "'face', 'step', 'slab')"); exec(compile(src, 'glb.py', 'exec'), g); g['M']['slab'] = ('calcada_slab', str(W / 'tex/slab'), .62, (4.8, 4.8)); g['FLAT']['slab'] = (.56, .48, .38); g['main']()
    (H / 'near.js').write_text(f"// made by parts/baixa_cross/build.py\n{names(key)}\nimport {{ cross }} from '../baixa_cross/cross.js';\nexport const {P['add']} = cross('{key}'{", true" if key in CAFE else ''}{ALSO.get(key, '')});\n")
    if key in SEATLESS: (H / 'near.js').write_text(seatless((H / 'near.js').read_text(), key, P['add']))
    print(key, 'outline', round(o.area), 'm2', len(o.exterior.coords), 'corners; middle outside:', away); return o, foot, S, g_
if __name__ == '__main__':
    F, G, rows = C.feet(), simple.ground(), json.loads((W / 'data/houses.json').read_text()); from PIL import Image, ImageDraw
    for key, P in PLACES.items():
        o, foot, S, k = make(key, P, F, G, rows); x0, y0, x1, y1 = o.bounds; s = 12; im = Image.new('RGB', (int((x1 - x0 + 4)*s), int((y1 - y0 + 4)*s)), 'white'); d = ImageDraw.Draw(im); q = lambda p: [((x - x0 + 2)*s, (y1 + 2 - y)*s) for x, y in p]
        for t, m in zip(S, k): d.polygon(q(t[:, :2]), fill=dict(asphalt='#5a5a60', sett='#8a8078', cubes='#d8d0c0').get(m, '#a09a90'))
        [d.polygon(q(largest(g).exterior.coords), fill='#ead0a8', outline='#604020') for g in foot.values()]; d.line(q(o.exterior.coords), fill='red', width=3); im.save(R / 'parts' / key / 'cache/plan.png')
