# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Land of the riverside from Santos to MAAT: outlines and surfaces of rocha, alcantara, junqueira, and one height field for all.
From Python: place(name) -> dict(outline, land, zones {kind: polygon}, coast, bank, blocks {way: polygon}); H(x, y) -> ground height.      ./run.sh land.py <out.png>   draws the plan of the whole length
Heights: laser ground, 2 m cells; water filled from the nearest land, smoothed over about 5 m."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]/'tools')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box
from shapely.ops import linemerge, unary_union, substring
from osm import W
HERE = pathlib.Path(__file__).resolve().parent; P = HERE.parent
NAMES = {'rocha': 'Rocha do Conde de Óbidos', 'alcantara': 'Alcântara', 'junqueira': 'Junqueira'}
line = lambda i: LineString(W[i]['pts'])
def _load(n, p):
    import importlib.util as u; s = u.spec_from_file_location(n, p); m = u.module_from_spec(s); s.loader.exec_module(m); return m
track = _load('river_track', P/'vehicles/track.py'); MAIN = shapely.MultiLineString(track.main()); shapely.prepare(MAIN)          # the shared Cascais railway
COAST = linemerge([line(i) for i in (437777688, 1341758742, 1341758741)]); assert COAST.geom_type == 'LineString'
if COAST.coords[0][0] > COAST.coords[-1][0]: COAST = COAST.reverse()
LAND = Polygon([*COAST.coords, (-943, 600), (-5997, 600)]).buffer(0)
NORTH = linemerge([line(822995030), line(1520884333)])          # northern track of the Cascais line
RAILS = [99001340, 822995028, 822995030, 1520884333, 98442381, 98442369, 98442374, 1208646411, 1321539760, 98442384]          # all tracks that lie in the walk; the disused ones in the port only as scars
SANTOS = [(-1604, -537), (-1612, -440), (-1614, -400), (-1606, -326), (-1575, -326)]          # parts/santos/outline.py, WEST
BORDER = -2695.          # rocha | alcantara
BANK = (-5000., -3822.)          # sloping bank with loose rocks between these x
def _north(off=5.):          # north fence of the railway as a line from west to east
    g = NORTH.parallel_offset(off, 'left' if NORTH.coords[0][0] < NORTH.coords[-1][0] else 'right'); g = g if g.coords[0][0] < g.coords[-1][0] else g.reverse(); return [p for p in g.simplify(.15).coords]
FENCE = _north()
FENCE = [p for p in FENCE if p[0] < -3352] + [(-3345, -276), (-3338, -250), (-3040, -238)] + [p for p in FENCE if p[0] > -3035]          # round both platforms of Alcantara-Mar and the north stairs of its underpass
def _barrier():          # where the fence really stands: at Alcantara-Mar south of Avenida da India, which runs between our outline (FENCE) and the platforms
    a = line(98429814).parallel_offset(4., 'right' if W[98429814]['pts'][0][0] < W[98429814]['pts'][-1][0] else 'left'); a = [p for p in sorted(a.coords) if p[0] > -3372]; f = LineString(FENCE)
    k = next(i for i in range(len(a) - 1) if LineString(a[i:i + 2]).intersects(f)); x = LineString(a[k:k + 2]).intersection(f); return [p for p in FENCE if p[0] < -3375] + a[:k + 1] + [(x.x, x.y)] + [p for p in FENCE if p[0] > x.x + .5]
BARRIER = _barrier()
CORNER = Polygon([(-4566, -340), (-4480.69, -340), (-4480.69, -411), (-4566, -402)])          # Junqueira: street beside the Cordoaria (Rua Mecia Mouzinho) as far as one sees from the avenue, and the level empty plot east of it; behind x -4480 the laser has a pit
RAILWAY = Polygon([(FENCE[0][0], -900), *FENCE, (FENCE[-1][0], -900)]).buffer(.4)          # everything on our side of the fence
def their(n): return Polygon(json.loads((P/n/'place.json').read_text())['outline']).buffer(0)
def plan(name):          # our own idea of the outline; outline() is what the page gets
    strip = Polygon([(-5400, -900), *[p for p in FENCE], (FENCE[-1][0], -900)]).buffer(0)
    east = Polygon([(-1604, -900), *SANTOS, (-1500, -326), (-1500, -900)])
    cut = dict(rocha=box(BORDER, -900, -1500, 0).difference(east), alcantara=box(-3790, -900, BORDER, 0), junqueira=box(-5400, -900, -3790, 0))[name]; g = strip.intersection(cut)
    if name == 'rocha': g = g.intersection(Polygon([*SANTOS[::-1], (-1604, -900), (-2700, -900), (-2700, 0), (-1575, 0)]))
    if name == 'alcantara': g = g.difference(their('docas').buffer(.01, join_style='mitre'))
    if name == 'junqueira':
        m = json.loads((P/'maat/place.json').read_text())['outline']; se, ne = m[1], m[2]; k = (ne[0] - se[0])/(ne[1] - se[1]); w = lambda y: se[0] + (y - se[1])*k          # MAAT's east edge, straight on over the railway
        g = g.difference(their('docas').buffer(.01, join_style='mitre')).intersection(Polygon([(w(-900), -900), (w(-200), -200), (-3700, -200), (-3700, -900)]))
    south = COAST.buffer(14 if name == 'junqueira' else 6); g = g.intersection(unary_union([LAND, south, *([Polygon(COAST.intersection(box(-3205, -700, -2255, -400)).envelope.exterior)] if name != 'junqueira' else [])]))          # a little water with it, and the whole dock
    g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); g = Polygon(g.exterior).simplify(.3); assert g.is_valid; return g
FIXED = [n for n in ('docas', 'maat', 'belem_river', 'santos') if (P/n/'place.json').exists()]          # their lines stay as they are (santos since 23 December, 13:50); arte_antiga and congressos end on ours
def snap():
    """The page hides the simple city by whole triangles, each by its middle: our outlines run along whole triangles, or there are holes and doubled ground (tools/zonecheck.py). Every triangle that touches our plan is ours. -> data/outlines.json"""
    city = _load('city_tiles', P/'cais_do_sodre/tiles.py'); mine = {n: plan(n) for n in NAMES}; U = unary_union([g.buffer(.02) for g in mine.values()]); fix = unary_union([their(n) for n in FIXED])
    X = city.read(U.buffer(60).bounds)[0]; q = shapely.polygons(X[:, :, :2]); k = shapely.area(q) > 1e-3; X, q = X[k], q[k]; c = X.mean(1)
    ok = (shapely.contains_xy(U, c[:, 0], c[:, 1]) | (shapely.area(shapely.intersection(q, U)) > .5)) & ~shapely.contains_xy(fix, c[:, 0], c[:, 1]); every = shapely.union_all(q, grid_size=.01).buffer(.02); x = c[:, 0]; part = np.where(x > BORDER, 0, np.where(x > -3790, 1, 2)); done, out = fix, {}
    for i, n in enumerate(('rocha', 'alcantara', 'junqueira')):          # .8: slits up to 1.6 m wide between the triangles are closed, nobody else would make the ground in them
        g = shapely.union_all(q[ok & (part == i)], grid_size=.01).union(mine[n].difference(every)).buffer(.8, join_style='mitre').buffer(-.8, join_style='mitre').difference(done.buffer(.005, join_style='mitre')); G = sorted(getattr(g, 'geoms', [g]), key=lambda p: -p.area); print(n, 'plan', round(mine[n].area), 'm2, with whole triangles', round(G[0].area), 'left out', [round(p.area, 1) for p in G[1:] if p.area > 1], 'holes', [round(Polygon(h).area, 1) for h in G[0].interiors if Polygon(h).area > 1]); g = Polygon(G[0].exterior).simplify(.02); assert g.is_valid; done = done.union(g); out[n] = [[round(a, 2), round(b, 2)] for a, b in g.exterior.coords]
    (HERE/'data/outlines.json').write_text(json.dumps(out))
def outline(name):
    f = HERE/'data/outlines.json'
    if not f.exists(): snap()
    return Polygon(json.loads(f.read_text())[name]).buffer(0)
ROAD = dict(primary=7.4, primary_link=7., secondary=7., tertiary=7., residential=6.4, service=5.4, unclassified=6.); NOT = {98709811}
OWN = {98960366, 98709799, 155614402}          # both Gares and the museum: built by hand in port.py
_tall = {}
def levels(name, g):
    """Ground at the foot of a building (all round it: under a roof the field is only a guess) and its eaves in the laser; 3 m where it is too small for the laser."""
    if name not in _tall: t = np.load(HERE/f'cache/tall_{name}.npz'); s = t['s']; _tall[name] = (*np.meshgrid(t['x0'] + 2*np.arange(s.shape[1]), t['y0'] + 2*np.arange(s.shape[0])), s)
    X, Y, s = _tall[name]; e = g.buffer(2.5).exterior; p = np.array([e.interpolate(k).coords[0][:2] for k in np.arange(0, e.length, 2.)]); p = p[shapely.contains_xy(LAND, *p.T)]; foot = float(np.median(H(*p.T))); m = shapely.contains_xy(g.buffer(-1), X, Y)
    return foot, float(np.nanpercentile(s[m], 60)) if m.sum() > 3 else foot + 3.
def zones(name, o):
    """Surfaces by priority, each cut out of what is left."""
    land = o.intersection(LAND); z = {k: [] for k in ('building', 'ballast', 'cycle', 'road', 'paving', 'grass')}; blocks = {}
    for i, w in W.items():
        t, p = w['tags'], w['pts']; ring = len(p) > 3 and p[0] == p[-1]
        if not any(-5400 < q[0] < -1500 for q in p): continue
        g = LineString(p)
        if not g.intersects(o): continue
        if t.get('building') and ring:
            g = Polygon(p).buffer(0)
            if t['building'] == 'roof' or not o.contains(g.centroid): continue
            if i in OWN: blocks[i] = g; continue          # ground goes on under them: the models are slimmer than the map's footprints
            foot, top = levels(name, g)
            if top - foot >= 1.6: blocks[i] = g; z['building'].append(g)          # else nothing stands there in the laser: plain ground
        elif t.get('bridge') or t.get('tunnel') or t.get('layer') in ('1', '2', '4', '-1'): continue
        elif i in RAILS: z['ballast'].append(g.buffer(2.15 if i in (99001340, 822995028, 822995030, 1520884333) else 1.7, cap_style='flat'))
        elif t.get('highway') in ROAD: n = int(t.get('lanes') or 0); wide = n > 2 and LineString(FENCE).distance(g) < 14 and not RAILWAY.contains(g.centroid); z['road'].append(g.buffer(1.75*n).difference(RAILWAY) if wide else g.buffer(ROAD[t['highway']]/2))          # Avenida da India: all its lanes, from the fence (the gutter in the laser) to the kerb. shortcut: Avenida de Brasilia keeps two lanes, widen when its lanes are drawn
        elif t.get('highway') == 'cycleway': z['cycle'].append(g.buffer(1.5, cap_style='flat'))
        elif t.get('highway') in ('footway', 'pedestrian', 'path'): z['paving'].append(Polygon(p).buffer(0) if ring and t.get('area') == 'yes' else g.buffer(2. if t['highway'] == 'pedestrian' else 1.2))
        elif t.get('amenity') == 'parking' and ring: z['road'].append(Polygon(p).buffer(0))
        elif ring and (t.get('landuse') in ('grass', 'meadow') or t.get('leisure') in ('garden', 'park', 'pitch') or t.get('natural') in ('grassland', 'scrub')): z['grass'].append(Polygon(p).buffer(0))
    if name == 'junqueira':
        side = lambda a, b: COAST.buffer(b).difference(COAST.buffer(a)).intersection(LAND).intersection(box(BANK[0] - 100, -700, -3780, -300)); band = side(0, 18)
        z['cycle'] = [g.difference(band) for g in z['cycle']] + [side(8, 11.4)]; z['paving'] = [g.difference(band) for g in z['paving']] + [side(4.2, 8)]; z['road'] = [side(11.4, 17.)] + z['road']; z['grass'] = [g.difference(side(0, 11.4)) for g in z['grass']]
        c = json.loads((HERE/'data/city_ground.json').read_text()); no = NORTH.buffer(7.2).intersection(RAILWAY).union(side(0, 17.)); [z[k].append(shapely.from_geojson(json.dumps(c[k])).intersection(NORTH.buffer(30).union(CORNER)).difference(no)) for k in ('road', 'paving')]          # both avenues, which our map lacks before the Cordoaria (avenue.py); the car park at -4600, -460 stays a lawn: trees stand all over it in the laser
        slope = side(0, 4.2).intersection(box(BANK[0] - 100, -700, BANK[1], -300)); land = land.difference(slope)
    else: slope = Polygon()
    out, left = {}, land
    for k in z: g = unary_union(z[k]).intersection(left).buffer(-.05, join_style='mitre').buffer(.05, join_style='mitre') if z[k] else Polygon(); out[k] = g; left = left.difference(g)
    corridor = NORTH.buffer(11); out['gravel'] = left.intersection(corridor); left = left.difference(corridor)
    out['yard' if name != 'junqueira' else 'rough'] = left; return out, land, slope, blocks
_f = None
def field():
    """Smoothed laser ground on a 2 m grid: x0, y0, step, array."""
    global _f
    if _f is None:
        c = HERE/'cache/field.npz'
        if not c.exists():
            from height import height; from scipy.ndimage import distance_transform_edt, gaussian_filter
            x, y = np.meshgrid(np.arange(-5420, -1480, 2.), np.arange(-840, -180, 2.)); g = height(x.ravel(), y.ravel())[0].reshape(x.shape); ok = shapely.contains_xy(LAND.buffer(-2.5), x.ravel(), y.ravel()).reshape(x.shape) & np.isfinite(g) & (g > -8.2)
            i = distance_transform_edt(~ok, return_distances=False, return_indices=True); g = g[tuple(i)]; np.savez(c, g=gaussian_filter(g, 1.6).astype('f4'))
        _f = np.load(c)['g']
    return _f
def raw(x, y):
    from scipy.ndimage import map_coordinates
    return map_coordinates(field(), [(np.atleast_1d(y) + 840.)/2, (np.atleast_1d(x) + 5420.)/2], order=1, mode='nearest')
def H(x, y):
    x, y = np.atleast_1d(x), np.atleast_1d(y); h = raw(x, y)
    h = np.where(x < -4860, np.minimum(h, np.interp(x, [-4935, -4860], [-6.65, -6.3])), h)          # the end of the MAAT's roof lies over the border in the laser: level with MAAT's paving there
    d = shapely.distance(MAIN, shapely.points(x, y)); n = d < 9
    if n.any(): h = h.copy(); h[n] += (track.bed(x[n], y[n]) - h[n])*np.clip((9 - d[n])/5.5, 0, 1)          # beside both running tracks: the one height all river places share
    t = theirs()
    if t is not None: d, i = t[0].query(np.c_[x, y], k=6); w = np.where((shapely.contains_xy(CORNER.buffer(3), x, y) & (x > -4500))[:, None], 1/(d*d + .02), 1.); z = (t[1][i]*w).sum(1)/w.sum(1); wall = (x > -4495) & (x < -4480) & (y > -386) & (y < -341); h = h + (z - h)*np.where(wall, np.clip((x + 4481.3)/.55, 0, 1), np.clip(1 - (d[:, 0] - 1)/12, 0, 1))          # last: at a border the neighbour's height counts, at the tracks too; at the corner, where the city's ground goes up and down by 1.3 m, the nearest one most, and only behind the white wall, so that the plot stays level
    return h
_t = 0
def theirs():
    """Heights of docas and santos along our line (data/border_*.json, written by near.check.mjs --write): ours go over into them on 12 m. border_*_city.json comes from town.py --write. shortcut: half a kerb (.045) taken off the neighbours, since their files do not say what is raised; the simple city is measured at its surface, and so is belem_river south of the railway (12 cm at -4945, -408 otherwise)."""
    global _t
    if isinstance(_t, int):
        from scipy.spatial import cKDTree; r = [q for f in sorted((HERE/'data').glob('border_*.json')) for q in ([*v[:2], v[2] - .045*(not f.stem.endswith('_city') and not (f.stem == 'border_junqueira_belem_river' and v[1] < -390))] for v in json.loads(f.read_text()))]; _t = (cKDTree([q[:2] for q in r]), np.array([q[2] for q in r])) if r else None
    return _t
STRIP = Polygon([(-4943 + (y + 426)*39/122 + e, y) for y, e in ((-481, -.6), (-481, .1), (-424, .1), (-424, -.6))])          # MAAT's floor begins 0.5 m behind its own line: ours goes that far
def strips(name):          # ground we make outside our line: the city takes whole triangles away there (data/strips.json, town.py --write)
    f = HERE/'data/strips.json'; return ([STRIP] if name == 'junqueira' else []) + [Polygon(r).buffer(0) for r in (json.loads(f.read_text())[name] if f.exists() else [])]
def place(name):
    o = outline(name); z, land, slope, blocks = zones(name, unary_union([o, *strips(name)])); return dict(name=name, outline=o, zones=z, land=land, slope=slope, blocks=blocks)
COL = dict(building='#a8552f', ballast='#5c5048', cycle='#1c1c20', road='#77787c', paving='#e2d8c0', grass='#7fa050', gravel='#b7aa92', yard='#c4c2ba', rough='#a9b06a')
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.path import Path as MP; from matplotlib.patches import PathPatch
    f, axs = plt.subplots(3, 1, figsize=(24, 21)); D = {n: place(n) for n in NAMES}
    def fill(a, g, **k):
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and not q.is_empty: rs = [q.exterior, *q.interiors]; a.add_patch(PathPatch(MP.make_compound_path(*[MP(np.array(r.coords)) for r in rs]), **k))
    for a, (n, d) in zip(axs, D.items()):
        a.set_facecolor('#8fb4c8')
        for m in ('santos', 'docas', 'maat', 'cordoaria'):
            try: fill(a, Polygon(json.loads((P/m/'data/outline.json').read_text())) if m == 'santos' else their(m), fc='#ffd0f0', ec='#c02090', lw=1.5, alpha=.7)
            except FileNotFoundError: pass
        for q in D.values():
            for k, g in q['zones'].items(): fill(a, g, fc=COL[k], ec='none')
            fill(a, q['slope'], fc='#8a8478', ec='none'); fill(a, q['outline'], fc='none', ec='#d00000', lw=2)
        for i in RAILS: a.plot(*line(i).xy, 'k', lw=.7)
        x0, y0, x1, y1 = d['outline'].bounds; m = (x0 + x1)/2; a.set_xlim(m - 640, m + 640); a.set_ylim(-800 if n != 'junqueira' else -620, -230); a.set_aspect('equal'); a.set_title(f"{NAMES[n]}: {round(d['land'].area/1e4, 1)} ha, {len(d['blocks'])} buildings, outline {len(d['outline'].exterior.coords)} points", fontsize=16); a.grid(alpha=.25)
        print(n, {k: round(g.area) for k, g in d['zones'].items()}, len(d['outline'].exterior.coords))
    f.tight_layout(); f.savefig(sys.argv[1], dpi=75)
