# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Cascais railway for every place along the river: one shared line, one call.   Check and rail.json: uv run --offline -q --with numpy --with 'shapely>=2.1' --with rasterio --with pyproj python parts/vehicles/track.py

    track = load('parts/vehicles/track.py')          # by path (importlib), `kit` is a name many parts use
    got = track.railway(inside)                       # inside: your ground (shapely, project metres); clear: shapely area where no mast may stand
    got['bed'], got['iron'], got['wires']             # Soup: .get() -> T (n,3,3) metres, C linear colour, UV; bed wants the picture parts/alcantara/tex/track
    got['mast'], got['masts']                         # one mast at the origin (arm towards +x) and its places [x, y, z, turn, 1]

Heights: track.bed(x, y) is the shared ground under the ballast (laser, smoothed); bring your own ground to it there. Another height: railway(inside, H) with H(x, y) arrays. Rail top is H + 0.20, contact wire 5.5 over the rail, masts every 50 m counted from Cais do Sodré, so everything goes on over the borders between places. Other tracks (yards, sidings): lines=[LineString, ...], no wires.
The train runs on the same line: rail.json {out, back: points in the direction of travel; z: rail top every 20 m; stops: [metres, name]}."""
import importlib.util, json, pathlib, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
def load(name, path): s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
river = load('river_kit', ROOT / 'parts/alcantara/kit.py'); lin = river.lin
TOP, WIRE, EVERY, SIDE = .2, 5.5, 50., 2.9      # rail over the ground, wire over the rail, masts: apart, beside the middle of the northern track
SWITCH = 95417216      # the points a train leaves platform 3 by
STOPS = {'Santos': ((-1549, -380), (-1618, -373)), 'Alcântara-Mar': ((-3190, -259), (-3254, -270)), 'Belém': ((-5379, -297), (-5435, -282))}      # middles of the platforms, west and east bound
PLATFORM = 6 + 39.5      # Cais do Sodré, metres from the head of track 3 to the middle of the train (TRAIN.md, "Agreed with the station")

def ways(name):      # the ways of one track joined, in the order of the map
    osm = load('rail_osm', ROOT / 'parts/belem_river/osm.py'); W = {i: osm.line(i) for i, e in osm.W.items() if e.get('tags', {}).get('name') == 'Linha de Cascais - Via ' + name}; g = shapely.line_merge(shapely.union_all([LineString(p) for p in W.values()]))
    g = max(getattr(g, 'geoms', [g]), key=lambda l: l.length); return g, np.array(osm.line(SWITCH), float)
def even(p, step=1., sigma=5.):      # rounder corners, points 1 m apart; the ends stay
    g = LineString(p); s = np.linspace(0, g.length, round(g.length / step) + 1); q = np.array([g.interpolate(t).coords[0] for t in s]); h = round(4 * sigma / step); k = np.exp(-(np.arange(-h, h + 1) * step) ** 2 / 2 / sigma ** 2); k /= k.sum()
    return np.stack([np.convolve(np.r_[2 * a[0] - a[h:0:-1], a, 2 * a[-1] - a[-2:-h - 2:-1]], k, 'valid') for a in q.T], 1)
EDGE = {'3': ([(-2, .05), (178, .05), (192.8, .3), (207.4, 1.)], -1.75, '95417304'), '4': ([(-2, -7.2), (162, -7.3), (185.7, -7.1), (196.9, -6.9), (207.6, -6.4)], 1.70, '95417217')}      # E3, E4, _track in parts/cais_platforms/frame.py (needs Blender, so copied): change both together
def station(p, track):      # the first 250 m as Cais do Sodré built them: straight beside the platforms, up to 1.1 m beside the map; p runs west
    e, off, way = EDGE[track]; q = [(s, np.interp(s, *zip(*e)) + off) for s in (0, 120, 140, 150, 160, 170, 180, 190, 200, 207)] + sorted(tuple(v) for v in json.loads((ROOT / 'parts/cais_platforms/data/osm.json').read_text())['rails'][way] if v[0] > 212)
    a = np.arange(0, 250, 1.); t = np.interp(a, *zip(*q)); own = np.c_[-757 - .9425 * a + .334 * t, -662 + .334 * a + .9425 * t]; s = -.9425 * (p[:, 0] + 757) + .334 * (p[:, 1] + 662)
    print('platform', track, 'joins the map', np.round(LineString(p).distance(Point(own[-1])), 2), 'm beside it'); return np.r_[own, p[s > 262]]
def main():      # both running tracks, from Cais do Sodré to the west
    global _main
    if '_main' not in globals():
        p = json.loads((HERE / 'rail.json').read_text()); _main = LineString(p['up']), LineString(p['back'][::-1])
    return _main

def bed(x, y):      # the shared ground under the ballast, for points on or near the tracks
    g = main()[0]; z = np.array(json.loads((HERE / 'rail.json').read_text())['z']['up']); return np.interp(shapely.line_locate_point(g, shapely.points(np.atleast_1d(x), np.atleast_1d(y))), np.arange(len(z)) * 20., z) - TOP
def heights(p):      # rail top every 20 m from the laser; Cais do Sodré as built, -7.40 to 250 m
    sys.path.insert(0, str(ROOT / 'tools')); import height; g = LineString(p); s = np.arange(0, g.length + 20, 5.); q = np.array([g.interpolate(t).coords[0] for t in s]); z = height.height(*q.T)[0] + TOP; ok = np.isfinite(z); z = np.interp(s, s[ok], z[ok]); z = np.array([np.median(z[max(0, i - 6):i + 7]) for i in range(len(z))])
    z = np.where(s < 250, -7.40, z); k = np.exp(-(np.arange(-24, 25) * 5.) ** 2 / 2 / 30 ** 2); k /= k.sum(); z = np.convolve(np.r_[np.full(24, z[0]), z, np.full(24, z[-1])], k, 'valid'); return z[::4].round(3).tolist()
turned = lambda z, length: np.interp(length - np.arange(0, length + 20, 20.), np.arange(len(z)) * 20., z).round(3).tolist()      # the same heights counted from the other end
LOW = [(-4161, -456, .45), (-3404, -301, 0), (-2728, -319, 0)]      # bridges over the track (Alcântara session): the carrier hangs .3 over the contact wire within 15 m, the last number: how much lower the contact wire itself runs there
def under(xy):
    """0 far from a bridge, 1 within 15 m; and how much lower the contact wire is there"""
    k = np.stack([np.clip((30 - np.hypot(*(xy - b[:2]).T)) / 15, 0, 1) for b in LOW]); k = k * k * (3 - 2 * k); return k.max(0), (k * np.array([b[2] for b in LOW])[:, None]).max(0)
def mast(m, arm=9.2, rail=TOP):      # lattice mast of the photos 3 and 4: two channels, zigzag, long arm over both tracks, held from the top. Origin: ground
    c = lin('#8f9492'); w, d, top, a = .17, .13, 8.9, WIRE + rail + 1.55
    for x in (-w, w):
        for y in (-d, d): m.rod([x, y, -.6], [x * .6, y * .6, top], .028, c, 3)
    z = np.linspace(.2, top - .2, 13); f = lambda t: 1 - .4 * t / top
    for y in (-d, d):
        for i, (p, q) in enumerate(zip(z, z[1:])): s = 1 if i % 2 else -1; m.rod([s * w * f(p), y * f(p), p], [-s * w * f(q), y * f(q), q], .014, c, 3)
    m.box([0, 0, -.3], [1, 0], (.7, .7, .42), lin('#8d8a82'))
    m.rod([0, 0, a], [arm, 0, a], .045, c, 5); m.rod([0, 0, top - .1], [arm - .6, 0, a], .012, lin('#3a3a3a'), 3)
    for x in (SIDE, SIDE + 4.):      # insulators, the arm of each wire
        m.rod([x, 0, a], [x, 0, a - .34], .05, lin('#5a3324'), 6); m.rod([x, 0, a - .34], [x, 0, rail + WIRE + .1], .016, c, 3)
def railway(inside, H=None, lines=None, clear=None, fine=True):
    S = {k: river.Soup() for k in ('bed', 'iron', 'wires', 'mast')}; at = []; pair = main(); H = H or bed; clear = clear if clear is not None else shapely.Polygon(); inside = shapely.Polygon(inside) if not hasattr(inside, 'geom_type') else inside
    for i, g in enumerate(lines if lines is not None else pair):
        for q in river.lines(g.simplify(.02).intersection(inside)): river.rails(S['bed'], S['iron'], river.cut(q, 12 if fine else 40), H, i % 4)
    if lines is None:
        up, down = pair; hang = []
        for s0 in np.arange(EVERY, down.length, EVERY):
            for s in s0 + np.array((0, 6, -6, 12, -12, 18, -18)):
                p = np.array(down.interpolate(s).coords[0]); d = np.array(down.interpolate(s + .5).coords[0]) - down.interpolate(s - .5).coords[0]; d /= np.hypot(*d); n = np.array([d[1], -d[0]]); far = up.distance(Point(p)); foot = p + n * SIDE      # west bound: north is on the right hand
                if not clear.contains(Point(foot)): break
            else: hang.append(None); continue
            if not 3.2 < far < 6.5: hang.append(None); continue      # the fan of Cais do Sodré has its own masts
            two = np.array(up.interpolate(up.project(Point(p))).coords[0]); ends = [(q, float(np.ravel(H(q[:1], q[1:]))[0]) + TOP + WIRE) for q in (p, two)]; hang.append(ends)
            if inside.contains(Point(foot)): at.append([*foot.round(3), float(np.ravel(H(foot[:1], foot[1:]))[0]), float(np.arctan2(-n[1], -n[0])), 1.])
        mast(S['mast']); c = lin('#2e2e2e')
        for a, b in zip(hang, hang[1:]):
            if not a or not b: continue
            for (p, z), (q, y) in zip(a, b):
                if not inside.contains(Point((p + q) / 2)): continue      # a span belongs to the place its middle lies in
                near = min(np.hypot(*((p + q) / 2 - b[:2])) for b in LOW) < 60; n = 8 if fine else 2; m = 24 if near else n; t = np.linspace(0, 1, m + 1); xy = p + (q - p) * t[:, None]; k, drop = under(xy); low = z + (y - z) * t - drop; high = low + .3 + (.15 + .8 * (2 * t - 1) ** 2) * (1 - k)      # shortcut: straight between masts, no zigzag; at 700 m radius 0.4 m beside the middle, the pantograph is 0.8 m wide to each side
                for i, j in zip(range(0, m), range(1, m + 1)) if drop.any() else [(0, m)]: S['wires'].rod([*xy[i], low[i]], [*xy[j], low[j]], .012, c, 3)
                for i in range(m): S['wires'].rod([*xy[i], high[i]], [*xy[i + 1], high[i + 1]], .012, c, 3)
                if fine: [S['wires'].rod([*xy[i], low[i]], [*xy[i], high[i]], .005, c, 3) for i in range(m // n, m, m // n)]
    return dict(S, masts=at)

if __name__ == '__main__':
    up, switch = ways('Ascendente'); down, _ = ways('Descendente'); U, D = np.array(up.coords), np.array(down.coords)
    U = station(U if U[0, 0] > U[-1, 0] else U[::-1], '4'); D = station(D if D[0, 0] > D[-1, 0] else D[::-1], '3')[::-1]; print('from', D[0].round(), 'to', D[-1].round(), '; west', U[-1].round())
    # out: platform 3, its own track backwards as far as the points, over them, then the western track
    k = np.hypot(*(D - switch[-1]).T).argmin(); j = np.hypot(*(U - switch[0]).T).argmin(); assert np.hypot(*(D[k] - switch[-1])) < .1 and np.hypot(*(U[j] - switch[0])) < .1, 'the points are not where the map had them'
    out, back = even(np.r_[D[:k:-1], switch[::-1], U[j + 1:]]), even(D); uu = even(U)
    for a, b, n in ((back, D, 'back'), (uu, U, 'up')): d = np.array([LineString(b).distance(Point(q)) for q in a[::5]]); print(n, round(LineString(a).length), 'm, at most', d.max().round(3), 'm beside the map')
    stops = {}
    for n, l, e in (('out', LineString(out), 0), ('back', LineString(back), 1)):
        s = [(round(l.project(Point(v[e])), 1), k) for k, v in STOPS.items()]; end = (round(PLATFORM if n == 'out' else l.length - PLATFORM, 1), 'Cais do Sodré'); far = (round(l.length - 60 if n == 'out' else 60, 1), 'Algés')
        stops[n] = sorted([*s, end, far]); print(n, stops[n]); assert all(np.hypot(*(np.array(l.interpolate(l.project(Point(v[e]))).coords[0]) - v[e])) < 1.5 for v in STOPS.values())
    short = lambda p: np.array(LineString(p).simplify(.01).coords).round(3).tolist()
    (HERE / 'rail.json').write_text(json.dumps(dict(up=short(uu), out=short(out), back=short(back), stops=stops, z=dict(up=heights(uu), out=heights(out), back=turned(heights(back[::-1]), LineString(back).length))), separators=(',', ':'), ensure_ascii=False)); Z = json.loads((HERE / 'rail.json').read_text())['z']; print('steepest', np.abs(np.diff(Z['up'])).max() / 20 * 1000, 'per thousand; back starts', Z['back'][:2], 'ends', Z['back'][-3:]); print('rail.json', (HERE / 'rail.json').stat().st_size // 1000, 'kB')
    H = lambda x, y: np.zeros(len(np.atleast_1d(x))) - 6.7; W = shapely.box(-1604, -700, -1100, -100), shapely.box(-2695, -900, -1604, 0); A, B = railway(W[0], H), railway(W[1], H)
    for k in ('bed', 'iron', 'wires', 'mast'): t = A[k].get()[0]; assert np.isfinite(t).all(); print(k, len(t), 'triangles')
    M = np.array(A['masts'] + B['masts']); assert len({tuple(q[:2]) for q in M.tolist()}) == len(M); x = np.sort(M[:, 0]); print(len(M), 'masts, over the border at x -1604 the next ones are', np.diff(x)[np.searchsorted(x, -1604) - 1].round(1), 'm apart')
    tip = M[:, :2] + 9.2 * np.c_[np.cos(M[:, 3]), np.sin(M[:, 3])]; g = main(); assert all(LineString([a, b]).crosses(g[0]) and LineString([a, b]).crosses(g[1]) for a, b in zip(M[:, :2], tip)), 'an arm does not reach over both tracks'
    assert abs(A['iron'].get()[0][..., 2].max() + 6.7 - TOP) < 1e-6 and min(g[1].distance(Point(q)) for q in M[:, :2]) > 2.6
    for x, y, d in LOW:      # nothing of the wires may be higher than this under a bridge
        q = railway(shapely.box(x - 60, y - 60, x + 60, y + 60), H)['wires'].get()[0].reshape(-1, 3); q = q[np.hypot(q[:, 0] - x, q[:, 1] - y) < 13]; assert len(q) and q[:, 2].max() < -6.7 + TOP + WIRE - d + .33, (x, y, q[:, 2].max() + 6.7 - TOP if len(q) else 'no wire there'); print('bridge', x, 'highest wire over the rail', (q[:, 2].max() + 6.7 - TOP).round(2))
    b = railway(W[0], fine=False)['iron'].get()[0]; assert -7.6 < b[..., 2].min() and b[..., 2].max() < -6.9; print('ok')
