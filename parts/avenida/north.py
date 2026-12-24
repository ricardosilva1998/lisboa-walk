# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Marques de Pombal roundabout: the avenue's plan north of s 944. Kerbs, lawns and trees from the map (far/cache/plan-north.json) and the city's lists (city-*-north.json); where no kerb is mapped the roadway is its middle line times its lanes.
uv run -q --with numpy --with shapely --with pillow python parts/avenida/north.py     draws shots/02-roundabout.jpg"""
import json, math, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box, unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
from map import su
S0, S1 = 944, 1163                               # from the avenue's end to the park's edge
MIDDLE, REACH = (1060., 0.), 102.
ISLANDS = 693970787, 1049814372, 1049814373, 1280178819, 1278866579, 1419068606     # closed kerbs
ROADS = 'primary', 'secondary', 'tertiary', 'residential', 'trunk_link', 'primary_link'
WIDE = {312153400: 6.3, 442360582: 4.6, 259052609: 8.5}   # half width where buses stop, measured to the opposite kerb
SUNK = [box(1036, -82, 1080, -66.5), box(975, -64, 1014, -14)]     # shortcut: the two sunken metro yards are paved over at street level, open them when the station is built
B = math.radians(341.9)
def xy_(lon, lat): e, n = (lon + 9.13937) * 111320 * math.cos(math.radians(38.713798)), (lat - 38.713798) * 111000; return e * math.cos(B) - n * math.sin(B), e * math.sin(B) + n * math.cos(B)
def city(name): return json.loads((ROOT / f'far/cache/city-{name}-north.json').read_text())
def rings(name): return [Polygon([su(*xy_(*p[:2])) for p in r]).buffer(0) for q in city(name) for r in q['geometry']['rings'] if len(r) > 3]
def north(south):
    """south: the avenue's roadway; its lanes at s 944 run on to the outer ring."""
    m = json.loads((ROOT / 'far/cache/plan-north.json').read_text()); near = Point(MIDDLE).buffer(190); pts = lambda L: [tuple(map(float, su(*q))) for q in L]
    H = {h['id']: Polygon(pts(h['outline'])).buffer(0) for h in m['houses'] if h['tags'].get('building') not in ('roof', 'kiosk')}; H = {k: g for k, g in H.items() if g.intersects(near) and g.area > 90}; tags = {h['id']: h['tags'] for h in m['houses']}
    lines = [(a['id'], a['tags'], LineString(pts(a['line']))) for a in m['streets'] if len(a['line']) > 1]; lines = [q for q in lines if q[2].intersects(near)]
    blocks = [b for b in rings('blocks') if b.intersects(near) and b.area > 3000 and b.centroid.distance(Point(MIDDLE)) > 90 and not (-40 < b.centroid.y < 45 and b.centroid.x < 1000)]
    room = unary_union([Point(MIDDLE).buffer(REACH, 48), box(S0, -47.5, 1000, 53)]).intersection(box(S0, -200, S1, 200)); solid = unary_union([*blocks, *H.values()]); solid = solid.buffer(1.5, join_style='mitre').buffer(-1.5, join_style='mitre')
    region = max(shapely.get_parts(room.difference(solid)), key=lambda g: g.area)
    islands = [Polygon(g.coords).buffer(0) for i, t, g in lines if i in ISLANDS and g.is_ring]; green = [g for g in rings('green') if 8 < g.area < 4000 and g.intersects(region)]
    grass = unary_union([g for g in green if not any(g is not o and g.within(o.buffer(.3)) and g.area > .6 * o.area for o in green)])
    road = unary_union([g.buffer(WIDE.get(i, float(t.get('lanes', 2)) * 1.65 + .45), cap_style='flat', join_style='round') for i, t, g in lines if t.get('highway') in ROADS and t.get('tunnel') != 'yes' and not t.get('layer', '0').startswith('-')])
    cut = south.intersection(LineString([(S0 - .05, -60), (S0 - .05, 60)])); on = unary_union([box(S0 - 6, g.bounds[1], 972, g.bounds[3]) for g in shapely.get_parts(cut) if g.length > 2])
    road = unary_union([road.difference(box(0, -60, 966, 60)), on]).buffer(2.5).buffer(-2.5).difference(unary_union([*islands, grass.buffer(.7)])); road = road.buffer(-1.2).buffer(1.2).intersection(region)
    up = region.difference(road); specks = [g for g in shapely.get_parts(up) if g.area < 12]; road = unary_union([road, *specks]).buffer(.01).intersection(region); up = region.difference(road)
    centre = Polygon(next(g for i, t, g in lines if i == 693970787).coords); lawns = grass.intersection(up.buffer(-.3))
    T = [(*map(float, su(*xy_(q['geometry']['x'], q['geometry']['y']))), q['attributes']['ESPECIE_VA'] or '') for q in city('trees') if q['attributes']['OCUPACAO'] == 'Árvore']; T = [t for t in T if up.buffer(-.4).contains(Point(t[:2])) and t[0] > S0]
    lanes = [g.offset_curve(o) for i, t, g in lines if 'Rotunda' in t.get('name', '') or i in (312153400, 442360582, 311856444, 442360583, 442508395) for o in ((-1.65, 1.65) if t.get('lanes') == '3' else (0,))]
    cross = {str(i): dict(tags=t, pts=[list(p) for p in g.coords]) for i, t, g in lines if t.get('footway') == 'crossing' and g.intersects(region)}
    return dict(region=region, road=road, up=up, grass=lawns, centre=centre, trees=T, H=H, tags=tags, lanes=lanes, cross=cross, blocks=blocks, sunk=SUNK)
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    from plan import far, LOW; F = far(); n = north(unary_union([F[k] for k in LOW])); K = 6; U = 112; im = Image.new('RGB', (2 * U * K, (S1 - S0 + 6) * K), (250, 248, 240)); d = ImageDraw.Draw(im); f = lambda r: [((u + U) * K, (S1 + 3 - s) * K) for s, u in r]
    def draw(g, c):
        for q in shapely.get_parts(g):
            if q.geom_type == 'Polygon': lay = Image.new('L', im.size); e = ImageDraw.Draw(lay); e.polygon(f(q.exterior.coords), fill=255); [e.polygon(f(h.coords), fill=0) for h in q.interiors]; im.paste(c, mask=lay)
    draw(n['region'], (235, 228, 210)); draw(n['road'], (105, 105, 112)); draw(n['grass'], (120, 175, 90)); [draw(g, (200, 160, 140)) for g in n['H'].values()]; [d.line(f(g.coords), fill=(255, 255, 255), width=1) for g in n['lanes'] if g.geom_type == 'LineString']; [d.line(f(c['pts']), fill=(255, 230, 0), width=4) for c in n['cross'].values()]
    for s, u, k in n['trees']: x, y = f([(s, u)])[0]; d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(40, 110, 40) if 'Wash' not in k and 'Phoe' not in k else (220, 60, 40))
    im.save(HERE / 'shots/02-roundabout.jpg', quality=88); print('region', round(n['region'].area), 'road', round(n['road'].area), 'lawns', round(n['grass'].area), 'trees', len(n['trees']), 'crossings', len(n['cross']), [round(v) for v in n['region'].bounds])
