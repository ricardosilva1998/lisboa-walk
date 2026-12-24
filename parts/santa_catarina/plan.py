# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan of the Miradouro de Santa Catarina: map + 50 cm laser + the hand-read lines below -> data/plan.json, shots/01-plan.jpg, cache/laser.npz (ground and top every 50 cm).
uv run -q --with numpy --with shapely --with pillow --with rasterio --with pyproj python parts/santa_catarina/plan.py        (20 s, 0.3 GB; ends with its self-check)
Project metres: x east, y north, z = sea level + 10.3 lower. Lines read by eye from laser or photo say so; everything else is map (OpenStreetMap) or laser (DGT 2024)."""
import importlib.util, json, math, pathlib, sys
import numpy as np, shapely, shapely.ops
from shapely import LineString, Point, Polygon, box, unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'far')]
spec = importlib.util.spec_from_file_location('restauradores_plan', ROOT / 'parts/restauradores/plan.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)      # its far() and parts(); by path, because it is called plan too
BOX = R.BOX = (-905, -300, -655, -55); parts = R.parts
r2 = lambda pts: [[round(float(v), 2) for v in p] for p in pts]

# ---------- borders, proposed to the neighbours: name -> line, who is on the other side
BORDERS = {
 'west':       ([(-873.2, -164.9), (-883.9, -184.1)], 'simple city: Rua de Santa Catarina goes on to Travessa da Condessa do Rio'),
 'sol':        ([(-804.2, -138.6), (-809.6, -148.6)], 'simple city: Rua do Sol a Santa Catarina'),
 'hera':       ([(-782.5, -109.8), (-779.4, -103.9)], 'simple city: Rua da Hera, foot of its stair'),
 'combro':     ([(-726.2, -96.4), (-733.2, -88.4)], 'chiado (Bairro Alto grid): south pavement of Calçada do Combro, foot of the stair'),
 'calhariz':   ([(-677.4, -125.6), (-670.6, -134.9)], 'chiado (Bairro Alto grid): Largo do Calhariz'),
 'cabral':     ([(-760.4, -248.2), (-766.0, -257.6)], 'big-monuments (Bica): Travessa do Cabral'),
}
BICA = json.loads((ROOT / 'parts/bica/data/outline.json').read_text())['outline']      # ground the Bica team has already built (23 December, 11:20): our east border is their line, run this again when they move it
BICA_FRONTS = json.loads((ROOT / 'parts/bica/data/houses.json').read_text())
STREETS = {      # map way, metres to each side of its axis in which we look for ground (houses cut it to size), first and last metre of the way
 'Rua Marechal Saldanha': (23658744, 8.5, 0, None), 'Rua de Santa Catarina': (243501556, 12, 0, 90), 'Rua de Santa Catarina, bend': (310008523, 9, 0, None), 'Travessa de Santa Catarina': (310008391, 7, 0, None),
 'Rua de Santa Catarina, lane to the palace': (85253263, 6, 0, None), 'Rua Doutor Luís de Almeida e Albuquerque': (58981256, 5, 0, None), 'Rua do Sol a Santa Catarina': (35779442, 5, 0, 18), 'Rua do Almada': (23658779, 3.4, 0, None), 'Travessa do Cabral': (1460415266, 4, 0, 9), 'Travessa da Portuguesa, head': (59141467, 4, 0, 5)}
STAIRS = {       # map way, half width, steps (map's count; None: laser height / 17 cm), first and last metre of the way
 'Escadinhas da Travessa de Santa Catarina': (59141477, 3.2, 46, 0, None), 'Escadinhas da Rua da Hera': (58981257, 3.0, None, 0, None), 'Travessa da Portuguesa': (59141467, 4, 63, 5, None), 'Travessa da Laranjeira': (59141493, 4, 50, 0, None), 'Travessa da Laranjeira, foot': (1452472872, 4, None, 0, None),
 'Travessa do Sequeiro': (59141492, 4, None, 0, None), 'Terrace, kiosk to lane': (484390026, 1.6, 7, 0, None), 'Terrace, kiosk to esplanade': (1151081726, 1.6, 17, 0, None)}
THEIRS = 'w290237669 w290237677 w97006919 w476387978 w476387976 w475487260 w475487293 w476387980'.split()      # touch our ground, but their front is another street's: Combro, Calhariz, Calçada Salvador Correia, Rua dos Cordoeiros
SHUT = [Polygon(p) for p in ([(-803, -174), (-806, -187), (-802, -194), (-790, -201), (-783, -201.5), (-762, -187), (-753, -179.5), (-757, -174), (-776, -190.5)],      # garden of the Pharmacy Museum behind its wall
    [(-836, -164), (-823.4, -171.8), (-815, -154.6), (-826, -148.6)])]      # Pátio do Lancastre, private car park behind a gate

# ---------- read by eye from laser (+-0.5 m) and photos (data/photos.json)
ADAMASTOR = dict(x=-826.0, y=-227.2, z=36.4, top=41.9, size=[3.0, 3.4], plate=[-.75, -.66], face=[.2, -.98], source='laser: a solid block of 2.5 x 3 m, top z 41.7 to 41.9, ground 36.2 in front and 37.5 behind; plate to the esplanade, head turned to the right of it (south): photos 03, 05, 07')
TERRACE = {      # inside the park's outline; order counts, the first one takes the ground
 'kiosk platform':  ('slab',  [(-823.2, -234.2), (-820.3, -238.6), (-816.6, -241.3), (-812.9, -245.0), (-800.0, -234.5), (-806.0, -227.0), (-809.0, -227.0), (-818.0, -230.4)]),
 'planted slope':   ('green', [(-846.8, -196.0), (-846.2, -203.0), (-843.2, -207.0), (-841.0, -213.0), (-838.6, -220.0), (-836.6, -225.0), (-833.4, -229.2), (-830.6, -233.4), (-827.0, -237.0), (-824.0, -240.2), (-820.3, -238.6), (-823.2, -234.2), (-818.0, -230.4), (-809.0, -227.0), (-806.0, -224.0), (-812.0, -205.0), (-830.0, -190.0)]),
 'esplanade':       ('slab',  [(-870.0, -185.0), (-810.0, -185.0), (-810.0, -262.0), (-870.0, -262.0)])}
LEVEL = {'kiosk platform': lambda y: 36.7, 'esplanade': lambda y: 34.6 + .55 * min(1, max(0, (y + 240) / 33))}      # slabs are plain planes read from the laser away from the walls: at the walls the 50 cm ground runs down to the outside
BENCH = [(-843.6, -207.4), (-841.4, -213.2), (-839.0, -220.2), (-837.0, -225.2), (-833.8, -229.5), (-831.0, -233.7), (-827.6, -237.2)]      # stepped blocks of pale stone along the foot of the slope, photos 06, 07, 08
# laser crowns; the trunks of the street stand on the pavement, no photo shows them (review, 24 December)
TREES = [(-832.8, -202.6, 7.5, 'bare in January'), (-828, -215, 7.5, 'plane or similar, bare in January'), (-811, -213, 8, 'round crown, bare in January'), (-817, -227, 6.5, 'evergreen with ferny leaves (photos 00, 06)'), (-805, -225, 7),      # crowns from the laser; trunks may stand 1 to 2 m off
    (-875, -169, 4), (-869.6, -183.6, 5), (-855.5, -178.5, 3), (-847, -182.5, 4), (-841.8, -187.2, 4.5), (-836.5, -189, 3), (-777, -195, 5, 'garden of the museum')]
WALLS = {        # line, foot and top read from the laser at 1.2 m on both sides
 'edge of the esplanade': ([(-853.3, -206.8), (-850.1, -216.7), (-845.7, -229.0), (-839.1, -239.2), (-830.3, -248.3), (-820.3, -255.3), (-812.9, -244.1), (-801.5, -234.5)], 'dark leaning bars 1.2 m high on top (photo 11)'),
 'upper square over kiosk and lane': ([(-815.8, -218.1), (-792.0, -231.3)], 'iron railing 1.1 m on top (photo 14)'),
 'garden of the Pharmacy Museum': ([(-802.3, -174.2), (-805.4, -179.6), (-806.7, -183.9), (-806.3, -188.4), (-803.8, -192.4), (-790.8, -200.6), (-787.6, -201.8), (-783.4, -201.8), (-779.5, -199.9), (-761.4, -187.2), (-762.3, -185.8), (-753.1, -179.3)], 'stone wall about 1 m, green iron fence 2 m on top, two gates with figure lamps (photos 16, 20, 42)')}
FACTS = {
 'w242731077': dict(name='Museu da Farmácia (Palacete de Santa Catarina)', plaster='yellow', photo='16 20', floors=2, windows_0=10),
 'w476387977': dict(plaster='dark red, slatted dark top floor', photo='08 11 12'), 'w272456333': dict(plaster='ochre', photo='06 09'), 'w285262258': dict(plaster='beige, iron balconies', photo='23'),
 'w271452808': dict(plaster='white, grey foot', photo='53'), 'w285262253': dict(plaster='ochre, red door with a small tiled roof', photo='50 53'), 'w270896648': dict(plaster='blue and white tiles towards the Sequeiro stair', photo='55 56'), 'w271452806': dict(plaster='white', photo='55'),
 'w270897045': dict(plaster='pale pink', photo='57'), 'w270897046': dict(plaster='ochre over a grey foot', photo='57'), 'w290237676': dict(plaster='pale green', photo='57'), 'w290237678': dict(plaster='grey stone', photo='56'), 'w271657387': dict(plaster='pink (probably this house)', photo='37'),
 'w272456332': dict(name='Verride, Palácio de Santa Catarina', plaster='white', photo='06 09 18 23 42', floors=4, windows_0=7)}

def read():
    """Our corner of the map: points, ways, outlines by id. One file at a time, only what lies near (0.3 GB)."""
    from osm import xy
    W, N, seen = {}, [], set(); x0, y0, x1, y1 = BOX
    for f in ('osm-20', 'osm-21'):
        E = json.loads((ROOT / f'far/cache/{f}.json').read_text())['elements']; P = {e['id']: tuple(float(v) for v in xy(e['lat'], e['lon'])) for e in E if e['type'] == 'node'}
        for e in E:
            if e['type'] == 'way' and e['id'] not in W:
                p = [P[n] for n in e['nodes'] if n in P]
                if len(p) > 1 and any(x0 < x < x1 and y0 < y < y1 for x, y in p): W[e['id']] = dict(tags=e.get('tags', {}), p=p)
            elif e['type'] == 'node' and e.get('tags') and e['id'] not in seen and x0 < P[e['id']][0] < x1 and y0 < P[e['id']][1] < y1: seen.add(e['id']); N.append([*P[e['id']], e['tags']])
    return W, N

def laser():
    """Ground and top surface every 50 cm over BOX, kept in cache/laser.npz; G(x, y) and T(x, y) read them."""
    f = HERE / 'cache/laser.npz'; x0, y0, x1, y1 = BOX
    if not f.exists():
        from height import height
        X, Y = np.meshgrid(np.arange(x0, x1, .5), np.arange(y0, y1, .5)); g, t = height(X.ravel(), Y.ravel()); f.parent.mkdir(exist_ok=True); np.savez(f, g=g.reshape(X.shape).astype('f4'), t=t.reshape(X.shape).astype('f4'))
    d = np.load(f); g, t = d['g'], d['t']
    def look(a):
        def at(x, y):
            u, v = np.clip((np.asarray(x, float) - x0) * 2, 0, a.shape[1] - 1.001), np.clip((np.asarray(y, float) - y0) * 2, 0, a.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
            return a[j, i] * (1 - u) * (1 - v) + a[j, i + 1] * u * (1 - v) + a[j + 1, i] * (1 - u) * v + a[j + 1, i + 1] * u * v
        return at
    return look(g), look(t), g, t

def build():
    W, N = read(); G, T, _, _ = laser(); F, _, _ = R.far(); P = {k: Polygon(w['p']).buffer(0) for k, w in W.items() if len(w['p']) > 3 and w['p'][0] == w['p'][-1]}
    line = lambda i, a=0, b=None: shapely.ops.substring(LineString(W[i]['p']), a, b or 1e6); kiosk = 1583540240
    homes = {f'w{k}': g for k, g in P.items() if W[k]['tags'].get('building') not in (None, 'kiosk', 'roof') or k == 97006919}; solid = unary_union([*homes.values()]); mid = Point(-790, -180)
    def beyond(l):      # the ground on the neighbour's side of a border, 25 m deep
        a, b = np.array(l, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([d[1], -d[0]]); n = -n if (np.array(mid.coords[0]) - a) @ n > 0 else n; return Polygon([a, b, b + n * 25, a + n * 25])
    bica = Polygon(BICA).buffer(0); cut = unary_union([solid, *SHUT, bica, *(beyond(l) for l, _ in BORDERS.values())]); piece = {}; left = cut
    park = P[58972871]; stairs = {k: line(i, a, b).buffer(h, cap_style='flat') for k, (i, h, _, a, b) in STAIRS.items()}; square = P[290236167]
    for k, g in [*stairs.items(), ('Terrace', park), ('Rua de Santa Catarina, upper square', square), *((k, line(i, a, b).buffer(h, cap_style='square')) for k, (i, h, a, b) in STREETS.items())]: piece[k] = g.difference(left); left = left.union(g)
    region = unary_union([g.buffer(.02) for g in piece.values()]).difference(cut); region = max(parts(region.buffer(-.3).buffer(.3)), key=lambda g: g.area); region = Polygon(region.exterior, [h for h in region.interiors if Polygon(h).area > 6])
    return dict(W=W, N=N, G=G, T=T, F=F, P=P, homes=homes, piece={k: g.intersection(region) for k, g in piece.items()}, region=region, kiosk=P[kiosk], line=line, bica=bica)
def fronts(p):
    """Every house side that looks onto our ground: left and right end seen from the street, pavement height along it, eave (far/data/houses.json, laser), windows across as a first count."""
    far = json.loads((ROOT / 'far/data/houses.json').read_text())['houses']; out = []; drawn = [LineString([v['a'], v['b']]) for v in (BICA_FRONTS if isinstance(BICA_FRONTS, list) else BICA_FRONTS['houses'])]; reach = unary_union([p['region'].buffer(.5), SHUT[0]])
    bica_ids = {v['id'].rsplit('_', 1)[0] for v in (BICA_FRONTS if isinstance(BICA_FRONTS, list) else BICA_FRONTS['houses'])}      # agreed 23 December: a house in their list is wholly theirs
    for k, g in p['homes'].items():
        if k in THEIRS or k in bica_ids or not g.buffer(1.3).intersects(p['region']): continue
        r = list(shapely.simplify(shapely.geometry.polygon.orient(g), .15).exterior.coords)[:-1]; runs = []
        for a, b in zip(r, r[1:] + r[:1]):
            L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            if L < 1.5 or not any(reach.contains(Point(a[0] + (b[0] - a[0]) * t + d[1] * 1.2, a[1] + (b[1] - a[1]) * t - d[0] * 1.2)) for t in (.2, .5, .8)): continue
            if runs and runs[-1][1] == a and abs(runs[-1][2][0] * d[1] - runs[-1][2][1] * d[0]) < .12: runs[-1] = (runs[-1][0], b, d)
            else: runs.append((a, b, d))
        h = far.get(k); f = FACTS.get(k, {}); top = f.get('top') or (h[3] if h else None)
        if top is None: print('no height for', k, [round(v) for v in g.bounds]); continue
        for i, (a, b, d) in enumerate(runs):
            if any(LineString([a, b]).interpolate(.5, normalized=True).distance(v) < .6 for v in drawn): continue      # stands at Bica already
            L = math.dist(a, b); z = [round(float(p['G'](a[0] + (b[0] - a[0]) * t + d[1] * .8, a[1] + (b[1] - a[1]) * t - d[0] * .8)), 2) for t in (.05, .5, .95)]
            if top < max(z) + 1.5: continue      # its roof lies below our ground
            out.append(dict(id=f'{k}_{i}', a=r2([a])[0], b=r2([b])[0], z=z, top=top, length=round(L, 1), floors=f.get('floors') or max(1, round((top - sum(z) / 3 - .8) / 3.4)), windows=f.get(f'windows_{i}') or max(1, round(L / 3.1)), **{q: f[q] for q in ('name', 'plaster', 'photo') if q in f}))
    return out

def trees(p):
    out = []
    for x, y, r, *t in TREES:
        a = np.linspace(0, 6.28, 24); q = [p['T'](x + s * r * np.cos(a), y + s * r * np.sin(a)) for s in (0, .3, .6)]; g = float(p['G'](x, y)); out.append(dict(x=x, y=y, z=round(g, 2), height=round(float(np.max(q)) - g, 1), crown=r, **({'kind': t[0]} if t else {})))
    return out

def surfaces(p):
    """The ground cut into named pieces: (name, kind, polygon). Together they are the region, without gaps or overlaps."""
    F, G = p['F'], []; road = unary_union([F[k] for k in ('asphalt', 'sett', 'lane', 'tram') if k in F]).buffer(-.12).buffer(.12); lane = 'Rua de Santa Catarina, lane to the palace'
    for name, g in p['piece'].items():
        if name in STAIRS: G.append((name, 'steps', g)); continue
        if name == 'Terrace':
            left = g
            for n, (kind, ring) in TERRACE.items(): G.append((n, kind, left.intersection(Polygon(ring).buffer(0)))); left = left.difference(Polygon(ring).buffer(0))
            G.append(('terrace, rest', 'slab', left)); continue
        r = g.intersection(road) if name != lane else g.intersection(p['line'](STREETS[lane][0]).buffer(2.4))      # the lane: setts 4.8 m wide (photo 24)
        r = unary_union([q for q in parts(r) if q.area > 3]); G += [(name, 'sett', r), (name, 'pavement', g.difference(r))]
    return [(n, k, q) for n, k, g in G for q in parts(g)]

def border_z(p):
    seam = shapely.line_merge(p['region'].exterior.intersection(p['bica'].buffer(.1))); seam = [r2(shapely.simplify(l, .1).coords) for l in shapely.get_parts(seam) if l.length > 1.5]
    z = lambda l: [round(float(p['G'](*q)), 2) for q in l]
    return {**{f'bica {i + 1}': dict(line=l, z=z(l), neighbour='big-monuments (Bica): their outline as built') for i, l in enumerate(seam)}, **{n: dict(line=r2(l), z=[round(float(p['G'](*(np.array(l[0]) + (np.array(l[1]) - l[0]) * t))), 2) for t in (0, .25, .5, .75, 1)], neighbour=w) for n, (l, w) in BORDERS.items()}}

def main():
    p = build(); G = p['G']; S = surfaces(p); F = fronts(p); z = lambda pts: [round(float(v), 2) for v in G([q[0] for q in pts], [q[1] for q in pts])]
    stairs = []
    for name, (i, h, n, a, b) in STAIRS.items():
        l = list(p['line'](i, a, b).coords); e = z(l); top, low = max(e), min(e); n = n or round((top - low) / .17); stairs.append(dict(name=name, line=r2(l), z=e, width=2 * h, steps=n, rise=round((top - low) / n, 3), counted=STAIRS[name][2] is not None))
    walls = []
    for name, (l, what) in WALLS.items():
        q = []
        for (a, b) in zip(l, l[1:]):
            d = np.array([b[1] - a[1], a[0] - b[0]]) / math.dist(a, b) * 1.2; m = (np.array(a) + b) / 2; e = [float(G(*(m + d))), float(G(*(m - d)))]; q.append([round(min(e), 1), round(max(e), 1)])
        walls.append(dict(name=name, line=r2(l), foot_top=q, note=what))
    k = p['kiosk'].centroid; out = dict(units='metres, x east, y north, z = sea level + 10.3 lower', outline=r2(p['region'].exterior.coords[:-1]), holes=[r2(h.coords[:-1]) for h in p['region'].interiors], area=round(p['region'].area),
        borders=border_z(p), surfaces=[dict(name=n, kind=q, area=round(g.area, 1), ring=r2(g.exterior.coords[:-1]), z=[round(LEVEL[n](v[1]), 2) for v in g.exterior.coords[:-1]] if n in LEVEL else z(g.exterior.coords[:-1]), holes=[r2(h.coords[:-1]) for h in g.interiors]) for n, q, g in S if g.area > .05],
        stairs=stairs, walls=walls, houses=F, trees=trees(p), adamastor=ADAMASTOR, benches=dict(line=r2(BENCH), z=z(BENCH)), kiosk=dict(x=round(k.x, 2), y=round(k.y, 2), z=round(float(G(k.x, k.y)), 2), top=round(float(p['T'](k.x, k.y)), 1), ring=r2(p['kiosk'].exterior.coords[:-1])))
    draw(p, S, F, out); check(p, S, out); (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/plan.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    print(len(F), 'fronts,', round(sum(f['length'] for f in F)), 'm;', out['area'], 'm2 of ground'); return out

def draw(p, S, F, o):
    from PIL import Image, ImageDraw, ImageFont
    x0, y0, x1, y1 = -892, -264, -664, -82; s = 2560 / (x1 - x0); im = Image.new('RGB', (2560, int((y1 - y0) * s)), 'white'); d = ImageDraw.Draw(im); q = lambda c: [((v[0] - x0) * s, (y1 - v[1]) * s) for v in c]
    try: f, big = (ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', n) for n in (20, 27))
    except OSError: f = big = ImageFont.load_default()
    for g in p['homes'].values(): d.polygon(q(g.exterior.coords), fill='#e9e9e9', outline='#bbb')
    for h in {v['id'].split('_')[0] for v in F}: d.polygon(q(p['homes'][h].exterior.coords), fill='#d8c3b0', outline='#8a7462')
    d.polygon(q(SHUT[0].exterior.coords), fill='#cfe3bf')
    for n, k, g in S: d.polygon(q(g.exterior.coords), fill=dict(sett='#a89a8e', pavement='#efe0b4', steps='#e58b3c', slab='#d7dbe0', green='#a9cf8d')[k])
    for g in p['homes'].values():
        if any(Polygon(h).contains(g.representative_point()) for h in p['region'].interiors): d.polygon(q(g.exterior.coords), fill='#d8c3b0', outline='#8a7462')
    if p['region'].interiors: d.polygon(q(SHUT[0].exterior.coords), fill='#cfe3bf')
    for v in F: d.line(q([v['a'], v['b']]), fill='#7a2d10', width=5)
    for w in o['walls']: d.line(q(w['line']), fill='#8a2be2', width=6)
    d.line(q(BENCH), fill='#fff', width=12)
    for t in o['trees']: a, b = q([(t['x'], t['y'])])[0]; r = t['crown'] * s; d.ellipse([a - r, b - r, a + r, b + r], outline='#2c7a2c', width=3); d.ellipse([a - 4, b - 4, a + 4, b + 4], fill='#2c7a2c')
    d.polygon(q(p['kiosk'].exterior.coords), fill='#1f4d36'); a, b = q([(ADAMASTOR['x'], ADAMASTOR['y'])])[0]; d.ellipse([a - 18, b - 18, a + 18, b + 18], fill='#c00'); d.text((a - 150, b + 20), 'Adamastor', fill='#c00', font=big)
    for n, v in o['borders'].items(): d.line(q(v['line']), fill='#d00', width=7); a, b = q(v['line'])[0]; d.text((a + 8, b - 30), f"{n} z {v['z'][len(v['z']) // 2]}", fill='#d00', font=big)
    for x, y in [(-845, -222), (-838, -237), (-806, -231), (-800, -212), (-790, -205), (-845, -192), (-868, -174), (-803, -168), (-795, -149), (-758, -121), (-735, -137), (-712, -157), (-740, -175), (-765, -192), (-720, -186), (-752, -228)]: a, b = q([(x, y)])[0]; d.text((a, b), f"{float(p['G'](x, y)):.1f}", fill='#003a9b', font=f)
    for n, x, y in [('Rua de Santa Catarina', -868, -188), ('Rua Marechal Saldanha', -757, -170), ('Travessa de Santa Catarina', -791, -133), ('Museu da Farmácia', -795, -170), ('Verride', -785, -232), ('Rua do Almada', -741, -214), ('Travessa da Portuguesa', -776, -218)]: d.text(q([(x, y)])[0], n, fill='#111', font=big)
    for v in range(-880, x1, 20): a = q([(v, 0)])[0][0]; d.line([a, 0, a, 14], fill='#000'); d.text((a + 4, 0), str(v), fill='#000', font=f)
    for v in range(-260, y1, 20): b = q([(0, v)])[0][1]; d.line([0, b, 14, b], fill='#000'); d.text((2, b), str(v), fill='#000', font=f)
    (HERE / 'shots').mkdir(exist_ok=True); im.resize((1280, im.height // 2), Image.LANCZOS).save(HERE / 'shots/01-plan.jpg', quality=88)

def check(p, S, o):
    """Region in one piece and fully covered; ground against the city's own street levels, which do not come from the laser; stairs a person can climb; borders on the outline."""
    r = p['region']; u = unary_union([g for *_, g in S]); assert r.geom_type == 'Polygon' and r.difference(u.buffer(.03)).area < .5, r.difference(u.buffer(.03)).area
    assert abs(sum(g.area for *_, g in S) - u.area) < 1, 'pieces overlap'
    for x, y, z in ((-755, -183, 39.9), (-713, -153, 40.0), (-751, -222, 29.5)): got = float(p['G'](x, y)); assert abs(got - z) < .5, (x, y, z, got)      # docs/city/ground-levels.json: Marechal Saldanha twice, Rua do Almada
    assert 34.4 < float(p['G'](-838, -232)) < 35 and 36.4 < float(p['G'](-816, -236)) < 36.8 and 39.9 < float(p['G'](-808, -206)) < 40.4      # esplanade, kiosk, upper square
    for n, q in (('esplanade', [(-846, -211), (-843, -223), (-838, -232), (-830, -243)]), ('kiosk platform', [(-816, -236), (-806, -231)])):
        for x, y in q: assert abs(LEVEL[n](y) - float(p['G'](x, y))) < .25, (n, x, y, LEVEL[n](y), float(p['G'](x, y)))
    for t in o['stairs']: assert .09 < t['rise'] < .21, t
    for n, (l, _) in BORDERS.items(): assert LineString(l).buffer(.4).intersection(r.exterior).length > 2, n
    print('check: ok')

if __name__ == '__main__': main()
