# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The plan of the park from the map (far/cache/north-00.json), the city's tree list and our laser grid (laser.py): data/plan.json, place.json, shots/01-plan.jpg.
Frame of the avenue: s = metres along its axis, u = metres right (east) of it; the files are in project metres x, y.
uv run -q --with numpy --with shapely --with pillow python parts/parque/plan.py"""
import collections, glob, json, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box, unary_union
from shapely.ops import polygonize
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'parts/avenida')]
import guard; from map import su, xy; from north import xy_
RAW = json.loads((ROOT / 'far/cache/north-00.json').read_text())['elements']
N = {e['id']: xy_(e['lon'], e['lat']) for e in RAW if e['type'] == 'node'}; W = {e['id']: e for e in RAW if e['type'] == 'way'}
Z = np.load(HERE / 'data/laser.npz')
def pts(i): return np.array([N[n] for n in W[i]['nodes'] if n in N])
def frame(g): return shapely.transform(g, lambda p: np.c_[xy(*p.T)])           # (s, u) -> x, y
def back(g): return shapely.transform(g, lambda p: np.c_[su(*p.T)])
def z(x, y, kind='g'): s, u = su(x, y); return float(Z[kind][int(round(float(s))) - 1120, int(round(float(u))) + 290])
def outline():
    park = Polygon(pts(19750461)).buffer(0); terrace = frame(box(1750, -56, 1802, 52))     # the road behind the pillars and the half circle with the flag belong to the view
    ave = Polygon(json.loads((ROOT / 'parts/avenida/place.json').read_text())['outline']).buffer(0)
    seam = unary_union([park, ave]).buffer(6).buffer(-6).intersection(ave.buffer(12)).intersection(park.buffer(12))                # no strip of the simple city between the avenue's floor and ours
    g = unary_union([park, terrace, seam]).difference(ave.buffer(.01)); g = max(shapely.get_parts(g.buffer(-1).buffer(1)), key=lambda q: q.area); return snap(Polygon(g.exterior).simplify(.15).difference(ave).buffer(0), ave), ave
def snap(g, u):
    """Our edge runs along whole ground triangles of the simple city (the page hides them whole, by their middle) wherever the neighbour u does not fix it: no hole, nothing drawn twice. From parts/arte_antiga/plan.py, which cannot be imported; check: tools/zonecheck.py, outline()."""
    sys.path.append(str(ROOT / 'parts/cais_do_sodre')); import tiles; X = tiles.read(g.buffer(60).bounds)[0]; q = shapely.polygons(X[:, :, :2]); k = shapely.area(q) > 1e-3; c, q = X[k].mean(1), q[k]
    mine = shapely.contains_xy(g, c[:, 0], c[:, 1]); theirs = shapely.contains_xy(u, c[:, 0], c[:, 1]) & ~mine; fixed = theirs | shapely.intersects(q, u.buffer(.05)); side, V = {}, X[k][:, :, :2].round(2)
    for i, v in enumerate(V):
        for j in range(3): side.setdefault(frozenset((tuple(v[j]), tuple(v[j - 1]))), []).append(i)
    for _ in range(30):                      # a thin spike or notch changes sides, each change makes the edge shorter
        n = 0
        for i in np.flatnonzero(~fixed):
            l = {True: 0., False: 0.}
            for j in range(3):
                for o in side[frozenset((tuple(V[i][j]), tuple(V[i][j - 1])))]:
                    if o != i and not theirs[o]: l[bool(mine[o] == mine[i])] += float(np.hypot(*(V[i][j] - V[i][j - 1])))
            if l[False] > 1.6 * l[True]: mine[i] = not mine[i]; n += 1
        if not n: break
    whole = lambda a: shapely.union_all(a, grid_size=.01); g = whole(q[mine]).union(whole(q[theirs]).intersection(g)).union(g.difference(whole(q).buffer(.02))).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre').difference(u); g = max(shapely.get_parts(g), key=lambda p: p.area); return Polygon(g.exterior).difference(u)
def features(out):
    F = collections.defaultdict(list); add = lambda kind, g, i, t: F[kind].append(dict(id=i, tags={k: v for k, v in t.items() if k in KEEP}, g=g))
    for e in RAW:
        t = e.get('tags') or {}
        if e['type'] == 'way': p = pts(e['id']); g = None if len(p) < 2 else Polygon(p).buffer(0) if len(p) > 3 and e['nodes'][0] == e['nodes'][-1] and t.get('barrier') not in ('hedge', 'fence', 'wall', 'retaining_wall', 'kerb') else LineString(p)
        elif e['type'] == 'relation' and t.get('type') == 'multipolygon':
            r = {k: unary_union(list(polygonize(unary_union([LineString(pts(m['ref'])) for m in e['members'] if m['role'] == k and m['ref'] in W and len(pts(m['ref'])) > 1])))) for k in ('outer', 'inner')}; g = r['outer'].difference(r['inner'])
        else: continue
        if g is None or g.is_empty or not t or not g.intersects(out) or int(t.get('layer', 0) if t.get('layer', '0').lstrip('-').isdigit() else 0) < -1 or t.get('railway') or t.get('man_made') in ('pipeline', 'tunnel'): continue
        area = g.geom_type in ('Polygon', 'MultiPolygon'); i = e['type'][0] + str(e['id'])
        if out.contains(g.representative_point()) is False and g.intersection(out).length < 3: continue
        if 'building' in t: add('house', g, i, t)
        elif t.get('natural') == 'water' and area: add('water', g, i, t)
        elif t.get('barrier') in ('hedge', 'fence', 'wall', 'retaining_wall'): add(t['barrier'], g, i, t)
        elif t.get('highway') == 'steps': add('steps', g, i, t)
        elif t.get('landuse') == 'grass' and area or t.get('leisure') == 'garden' and area: add('green', g, i, t)
        elif t.get('leisure') in ('pitch', 'playground', 'swimming_pool') or t.get('natural') == 'sand': add('play', g, i, t)
        elif t.get('highway') in ('footway', 'path', 'pedestrian', 'service', 'residential', 'living_street', 'cycleway') and t.get('tunnel') != 'yes': add('area' if area else 'way', g, i, t)
        elif t.get('historic'): add('memorial', g, i, t)
    return F
KEEP = 'name building natural barrier highway width height surface step_count leisure sport historic layer covered roof:material landuse'.split()
def trees(out):
    T = []; shapely.prepare(out)
    for q in json.loads((ROOT / 'far/cache/city-trees-north.json').read_text()):
        a = q['attributes']; x, y = xy_(q['geometry']['x'], q['geometry']['y'])
        if a['OCUPACAO'] == 'Árvore' and shapely.contains_xy(out, x, y): s, u = map(int, map(round, map(float, su(x, y)))); top = float(Z['t'][s - 1122:s - 1117, u + 288:u + 293].max()); T.append([round(x, 2), round(y, 2), round(z(x, y), 2), round(top - z(x, y), 1), a['ESPECIE_VA'] or '?'])
    return T
def main():
    out, ave = outline(); F = features(out); T = trees(out); r = lambda c: [[round(float(a), 2), round(float(b), 2)] for a, b in c]
    ring = r(out.exterior.coords)[:-1]; own = Polygon(ring); clash = {}
    for f in sorted(glob.glob(str(ROOT / 'parts/*/place.json'))):
        if 'parque' not in f:
            try: a = Polygon(json.loads(pathlib.Path(f).read_text())['outline']).buffer(0).intersection(own).area
            except Exception as e: print('not read', f, e); continue
            if a > .5: clash[f] = round(a, 1)
    assert not clash, clash; assert own.is_valid
    def shape(g): return [dict(ring=r(p.exterior.coords), holes=[r(h.coords) for h in p.interiors]) for p in shapely.get_parts(g) if p.geom_type == 'Polygon'] or [dict(line=r(p.coords)) for p in shapely.get_parts(g) if p.geom_type == 'LineString']
    (HERE / 'data/plan.json').write_text(json.dumps(dict(outline=ring, border=[[a, b, round(z(a, b), 2)] for a, b in ring], trees=T, **{k: [dict(id=q['id'], tags=q['tags'], z=round(z(*q['g'].intersection(own).representative_point().coords[0]), 2), shape=shape(q['g'])) for q in v] for k, v in F.items()}), ensure_ascii=False))
    (HERE / 'place.json').write_text(json.dumps(dict(name='Parque Eduardo VII', add='addParque', outline=ring, hide=[], noCars=[])))
    print('m2', round(own.area), 'points', len(ring), {k: len(v) for k, v in F.items()}, 'trees', len(T), collections.Counter(t[4].split()[0] for t in T).most_common(14)); print('tree height', np.percentile([t[3] for t in T], [10, 50, 90, 99]).round(1), 'hedge m', round(sum(q['g'].length for q in F['hedge'])))
    draw(own, ave, F, T)
def draw(out, ave, F, T):
    from PIL import Image, ImageDraw, ImageFont
    K, S1, U0 = 2.3, 1830, -300; w, h = int(600 * K), int((S1 - 1125) * K); im = Image.new('RGB', (w + 520, h), (246, 243, 235)); d = ImageDraw.Draw(im); font = lambda n: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', n)
    q = lambda c: [((u - U0) * K, (S1 - s) * K) for s, u in np.c_[su(*np.asarray(c)[:, :2].T)]]
    def fill(g, c, line=None):
        for p in shapely.get_parts(g):
            if p.geom_type == 'Polygon': m = Image.new('L', im.size); e = ImageDraw.Draw(m); e.polygon(q(p.exterior.coords), fill=255); [e.polygon(q(i.coords), fill=0) for i in p.interiors]; im.paste(c, mask=m); line and d.line(q(p.exterior.coords), fill=line, width=2)
            elif p.geom_type == 'LineString': d.line(q(p.coords), fill=c, width=2)
    fill(ave, (226, 214, 196)); fill(out, (205, 218, 180))
    for e in RAW:                                                    # streets round the park
        t = e.get('tags') or {}
        if e['type'] == 'way' and t.get('highway') in ('primary', 'secondary', 'tertiary', 'residential', 'primary_link', 'tertiary_link', 'trunk') and t.get('tunnel') != 'yes' and len(pts(e['id'])) > 1: d.line(q(pts(e['id'])), fill=(190, 190, 194), width=int(3.2 * K * max(1, int(t.get('lanes', 2)) if t.get('lanes', '2').isdigit() else 2)))
    for k, c in (('area', (236, 226, 205)), ('green', (176, 204, 140)), ('play', (222, 190, 150)), ('water', (120, 175, 215))): [fill(v['g'].intersection(out), c) for v in F[k]]
    for v in F['way']: d.line(q(shapely.get_parts(v['g'])[0].coords), fill=(236, 226, 205), width=int(2.6 * K))
    for t in T: x, y = q([t[:2]])[0]; R = 1.6 * K if t[3] < 8 else 2.4 * K; d.ellipse([x - R, y - R, x + R, y + R], fill=(118, 158, 92))
    for v in F['house']: fill(v['g'], (190, 96, 72) if v['g'].area > 1500 else (170, 130, 115), (90, 40, 30))
    for v in F['steps']: d.line(q(v['g'].coords), fill=(150, 60, 170), width=5)
    for k, c in (('hedge', (20, 90, 30)), ('retaining_wall', (90, 90, 90)), ('wall', (90, 90, 90)), ('fence', (150, 150, 150))): [fill(v['g'], c) for v in F[k] if v['g'].geom_type != 'Polygon']
    d.line(q(list(out.exterior.coords)), fill=(215, 30, 30), width=4)
    for a in np.arange(0, out.exterior.length, 95): p = out.exterior.interpolate(a); x, y = q(p.coords)[0]; d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(215, 30, 30)); d.text((x + 7, y - 9), f'{z(p.x, p.y):.1f}', fill=(150, 0, 0), font=font(18), stroke_width=3, stroke_fill=(255, 255, 255))
    for n, (s, u, _) in enumerate(PLACES, 1): x, y = (u - U0) * K, (S1 - s) * K; d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=(20, 40, 90), outline=(255, 255, 255), width=2); d.text((x, y), str(n), fill=(255, 255, 255), font=font(20), anchor='mm')
    for s, u, t in STREETS: d.text(((u - U0) * K, (S1 - s) * K), t, fill=(60, 60, 70), font=font(19), anchor='mm', stroke_width=3, stroke_fill=(255, 255, 255))
    x = w + 20; d.text((x, 24), 'Parque Eduardo VII: plan', fill=(20, 40, 90), font=font(32)); y = 84
    for n, (_, _, t) in enumerate(PLACES, 1): d.text((x, y), f'{n:2d}  {t}', fill=(30, 30, 30), font=font(20)); y += 34
    y += 20
    for t, c in (('our border, red numbers = ground height in m', (215, 30, 30)), ('hedge line from the map', (20, 90, 30)), ('stairs', (150, 60, 170)), ('retaining wall', (90, 90, 90)), ('tree from the city list', (118, 158, 92)), ('Avenida team (Marquês)', (226, 214, 196))): d.rectangle([x, y + 4, x + 22, y + 18], fill=c); d.text((x + 32, y), t, fill=(30, 30, 30), font=font(19)); y += 30
    X, Y = x + 20, y + 30; d.line([X, Y, X + 100 * K, Y], fill=(0, 0, 0), width=4); d.text((X, Y + 8), '100 m. Up = along the avenue (compass 326)', fill=(0, 0, 0), font=font(18)); im.resize((1280, round(1280 * h / (w + 520))), Image.LANCZOS).save(HERE / 'shots/01-plan.jpg', quality=90)
PLACES = [(1470, -4, 'Sloping lawn, hedges in meanders'), (1590, 40, 'Two wide walks, lamps, trees'), (1762, -34, 'Four pillars (two pairs)'), (1788, -7, 'Flag on the half circle'), (1743, 2, '25 April memorial, water basin'), (1478, 120, 'Pavilhão Carlos Lopes'), (1690, -105, 'Estufa Fria (slatted roof)'), (1722, -175, 'Warm and dry greenhouses'), (1605, -122, 'Lake'), (1508, -140, 'Playground'), (1388, -115, 'Sports club, tennis'), (1675, 93, 'Pond, café'), (1358, 97, 'Fountain'), (1190, -4, 'Lower end at the roundabout')]
STREETS = [(1450, -283, 'R. Castilho'), (1330, 214, 'Av. Sidónio Pais'), (1772, 120, 'Al. Cardeal Cerejeira'), (1192, -215, 'R. J. A. de Aguiar'), (1140, 0, 'Marquês de Pombal'), (1172, 170, 'Av. Fontes P. de Melo'), (1816, 0, 'Jardim Amália Rodrigues (simple city)')]
if __name__ == '__main__': main()
