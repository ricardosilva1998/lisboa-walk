# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Facts of Calçada do Duque: edges, flights, walls, whose house is whose. No output; plan.py and build.py read it. Metres: x east, y north, z = height above sea - 10.3.
Heights: laser (cache/laser.npz, from study.py). Edges: feet of the houses and walls in OpenStreetMap (data/map.json). Photos: chiado-carmo 1340 to 1398."""
import json, math, pathlib; import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box; from shapely.ops import unary_union
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]
MAP = json.loads((W / 'data/map.json').read_text())['ways']; ring = lambda i: MAP[str(i)]['p']; house = lambda i: Polygon(ring(i)).buffer(0)
_L = np.load(W / 'cache/laser.npz')
def smooth(a):      # holes and single stones out: middle value of 5 x 5, then mean of 3 x 3
    p = np.pad(a, 2, mode='edge'); m = np.nanmedian(np.lib.stride_tricks.sliding_window_view(p, (5, 5)).reshape(*a.shape, 25), 2); p = np.pad(m, 1, mode='edge'); return np.nanmean(np.lib.stride_tricks.sliding_window_view(p, (3, 3)).reshape(*a.shape, 9), 2)
GROUND = smooth(_L['ground'].astype(float)); X0, Y0 = float(_L['x0']), float(_L['y0'])
def laser(x, y, a=GROUND):
    i, j = np.clip((np.asarray(x, float) - X0) * 2, 0, a.shape[1] - 1.001), np.clip((np.asarray(y, float) - Y0) * 2, 0, a.shape[0] - 1.001); p, q = i.astype(int), j.astype(int); u, v = i - p, j - q
    return (a[q, p] * (1 - u) + a[q, p + 1] * u) * (1 - v) + (a[q + 1, p] * (1 - u) + a[q + 1, p + 1] * u) * v

# left and right of somebody going up; a gap in LEFT is the mouth of a side street
LEFT = [(-149.46, -4.37), (-154.57, 1.29), (-164.29, 10.25), (-178.43, 23.18), (-184.63, 24.47), (-192.66, 25.39), (-206.89, 27.59), (-211.99, 27.8), (-223.15, 35.08), (-234.53, 31.68), (-239.73, 30.13), (-245.73, 28.33), (-250.98, 26.76), (-260.21, 24.), (-265.04, 22.55), (-279.46, 18.23), (-286.49, 16.14), (-291.93, 14.51), (-297.33, 12.9), (-304.21, 10.84)]
FOOT = (-147.55, 1.2)      # the pier at the foot of the parapet
RIGHT = [FOOT, (-149.87, 3.6), (-155.03, 8.92), (-159.97, 14.01), (-174.84, 29.32), (-178.41, 29.69), (-196.12, 31.56), (-202.1, 31.9), (-232.78, 46.18), (-243.22, 43.9), (-241.36, 34.68), (-250.77, 31.92), (-288.62, 20.82), (-304.55, 16.13)]
AXIS = LineString([(-142.36, -6.68), (-146.43, -1.82), (-176.15, 25.89), (-210.26, 32.7), (-226.43, 41.13), (-233.72, 40.39), (-237.93, 33.14), (-262.78, 25.71), (-305.91, 12.81)])
def across(s, turn=None):      # the street's width at s metres along the axis: left and right point
    p = AXIS.interpolate(s); a, b = AXIS.interpolate(max(0, s - .4)), AXIS.interpolate(s + .4); d = np.array(turn or (b.x - a.x, b.y - a.y), float); d /= np.hypot(*d); out = []
    for line, k in ((LEFT, 1), (RIGHT, -1)):
        r = LineString([p, (p.x - k * d[1] * 16, p.y + k * d[0] * 16)]).intersection(LineString(line)); assert not r.is_empty, f'no edge at {s}'; q = min(getattr(r, 'geoms', [r]), key=p.distance); out.append((round(q.x, 3), round(q.y, 3)))
    return out
def at(s, z, turn=None): l, r = across(s, turn); return dict(l=l, r=r, z=z)
def west(x, z):      # beside the school the steps run due north and south
    f = lambda line: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(line, line[1:]) if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]); return dict(l=(x, round(f(LEFT), 3)), r=(x, round(f(RIGHT[7:10]), 3)), z=z)
SE, ESE, UP = (-.7313, .6819), (-.9806, .1958), (-.9582, -.2866)      # directions of the straight stretches
# seven flights with (nearly) level ground between them; map: 152 steps to the school, then 42, then 40
FLIGHTS = [[at(9.4, 13.22, SE), at(13.6, 15.02, SE), at(22, 17.22, SE)], [at(26.6, 17.45, SE), at(43.4, 21.9, SE)], [at(50.2, 22.35, ESE), at(63.4, 26.3, ESE)], [at(66.6, 26.5, ESE), at(75.6, 29.5, ESE)],
           [west(-217.6, 30.72), west(-223.15, 32.4), west(-232.78, 35.1), west(-234.2, 35.5)], [at(119.6, 35.8, UP), at(139.4, 41.6, UP)], [at(148.4, 42.4, UP), at(160.3, 45.7, UP)], [at(167.4, 45.98, UP), at(175.2, 47.8, UP)]]
QUADS = [Polygon([a['l'], a['r'], b['r'], b['l']]) for f in FLIGHTS for a, b in zip(f, f[1:])]
TOP_X = -302.45      # São Roque's outline begins at -302.5

HOUSES = [96301737, 96301764, 96301747, 96301770, 96301789, 96301730, 96527794, 96527796, 96527820, 96527816, 96527824, 289598377, 96527813, 96527804, 96527838, 96527800, 96301765, 96301731, 96527803, 1068931570]
MOUTHS = [(-210.26, 32.7, -205.2, 18.9), (-237.93, 33.14, -235.4, 21.), (-262.78, 25.71, -258.3, 14.6)]      # Rua do Duque, da Condessa, da Oliveira ao Carmo: axis from our street to where we stop
SLOTS = [Polygon([(-206.89, 27.59), (-202.6, 16.9), (-208.05, 17.4), (-211.99, 27.8)]), Polygon([(-234.53, 31.68), (-232.65, 21.2), (-237.9, 21.2), (-239.73, 30.13)]), Polygon([(-260.21, 24.), (-257., 16.85), (-261.9, 15.3), (-265.04, 22.55)])]
street = Polygon(LEFT + RIGHT[::-1]).buffer(0)
garden = Polygon([(-215.75, 38.66), (-212.74, 66.04), (-242.56, 57.43), (-245.46, 56.58), (-244.62, 51.66), (-243.22, 43.9), (-232.78, 46.18)])      # above the red wall, before the school
BAR = Polygon([(-149.87, 3.6), (-155.03, 8.92), (-150.69, 9.91), (-149.12, 4.32)])      # low red bar under the parapet, terrace on its roof
FOOTWAY = Polygon([FOOT, (-145.7, 1.75), (-145.7, 3.3), (-146.7, 5.4), (-148.7, 10.6), (-150.69, 9.91), (-149.12, 4.32), (-149.87, 3.6)])      # before the bar: the simple city's ground lies up to 1.6 m too high there
LANDING = LineString([FOOT, LEFT[0]]); APRON = Polygon([FOOT, LEFT[0], (-147., -5.21), (-145.09, .36), (-145.7, 1.75)])      # the footway before the lowest step (photos 1351, 1355); the simple city's road lies up to 0.85 m lower there (24 December)
CORNER = (-202.06, 34.3); NOTCH = Polygon([RIGHT[7], CORNER, (-209.3, 35.84), (-209.3, 35.2)])      # between the end of the red wall, the school's corner and the street's edge: had neither ground nor wall (Ground, 24 December)
def outline():
    others = unary_union([Polygon(json.loads(p.read_text())['outline']).buffer(0) for p in R.glob('parts/*/place.json') if p.parent.name not in ('duque', 'cais', 'river') and len(json.loads(p.read_text()).get('outline') or []) > 2])
    solid = unary_union([house(i) for i, w in MAP.items() if 'building' in w['tags'] and len(w['p']) > 3 and int(i) not in HOUSES])
    slots = unary_union([s.buffer(.3) for s in SLOTS]); edge = LineString(RIGHT[:10]).buffer(.5, cap_style='flat')
    o = unary_union([street.intersection(box(TOP_X, -60, -100, 100)), garden, BAR.buffer(.05), FOOTWAY, APRON, NOTCH, slots, edge, *[house(i).buffer(.05) for i in HOUSES]]).difference(solid.buffer(-.02)).difference(others.buffer(.02, join_style='mitre'))
    o = max(getattr(o, 'geoms', [o]), key=lambda g: g.area); o = o.buffer(-.15, join_style='mitre').buffer(.15, join_style='mitre'); o = max(getattr(o, 'geoms', [o]), key=lambda g: g.area); return Polygon(o.exterior).simplify(.04)
# the wall on the right, foot to top: (x, y, z of the top). Laser; the swing at the bend from photos 1340, 1345, 1389
def swing(n=9): return [(-177.4 + 4.6 * t, 29.58 - 2.45 * max(0, t - .5) * 1.0, 30.7 - 6.2 * math.sin(math.pi / 2 * t)) for t in np.linspace(0, 1, n)]
if __name__ == '__main__':
    o = outline(); print('outline', round(o.area), 'm2', len(o.exterior.coords), 'corners', [round(v) for v in o.bounds]); steps = 0
    for f in FLIGHTS:
        for a, b in zip(f, f[1:]): L = (math.dist(a['l'], b['l']) + math.dist(a['r'], b['r'])) / 2; n = round((b['z'] - a['z']) / .146); steps += n; print('flight', a['z'], '->', b['z'], f"{L:.1f} m, {n} steps, run {L / n:.2f}, wide {math.dist(a['l'], a['r']):.1f} to {math.dist(b['l'], b['r']):.1f}")
    print(steps, 'steps')
