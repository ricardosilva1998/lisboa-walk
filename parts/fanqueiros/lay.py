# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shape of the street: walls, kerbs, mouths of the side streets, heights. Houses (houses.py) and ground (ground.py) read the same numbers. World metres, x east, y north, true z.
uv run -q --with numpy --with shapely python parts/fanqueiros/lay.py      self-check"""
import json, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; _F = json.loads((HERE / 'data/floor.json').read_text()); _Y, _Z = -np.array(_F['y']), np.array(_F['z'])
NORTH, SOUTH, STEP = -118.5, -650.0, .12                           # Figueira's edge; the border of parts/cebolas (END); height of the kerb
_W = [(-118.5, 174.6), (-171.7, 174.1), (-257, 173.3), (-337.3, 172.6), (-404.5, 172.0), (-498.5, 171.1), (-540.7, 170.7), (-549.7, 169.6), (-583.1, 169.5), (-596.7, 169.8), (-609.7, 169.4), (-640.3, 168.6)]
_E = [(-118.5, 185.1), (-191.1, 184.4), (-268.1, 183.7), (-352, 183.0), (-415.7, 182.4), (-498.6, 181.6), (-540.9, 181.2), (-583.3, 180.8), (-646.5, 180.1)]
_KW = [(-118.5, 1.38), (-130, 1.6), (-639, 1.6), (-645.2, .1)]; _KE = [(-118.5, 1.87), (-130, 1.6), (-642, 1.6), (-647.6, 2.9)]      # wall to kerb's outer edge; at Figueira the kerbs stand at x 175.98 and 183.23
_at = lambda T, y: float(np.interp(-y, [-a for a, _ in T], [b for _, b in T]))
west, east = (lambda y: _at(_W, y)), (lambda y: _at(_E, y)); kw, ke = (lambda y: west(y) + _at(_KW, y)), (lambda y: east(y) - _at(_KE, y))
# mouths: name, side, north wall, south wall (y at the street), x where our floor ends, half width of the roadway (0: paved from wall to wall), laser profile
MOUTHS = [('justa', 'W', -171.7, -190.9, 160.7, 3.2, 'justa'), ('assuncao', 'W', -257.0, -266.0, 159.8, 0, 'assuncao'), ('vitoria', 'W', -337.3, -345.6, 158.7, 0, 'vitoria'), ('nicolau', 'W', -404.5, -438.2, 161.0, 3.2, 'nicolau'), ('conceicao', 'W', -498.5, -507.4, 156.9, 3.0, 'conceicao'), ('juliao', 'W', -540.7, -549.7, 157.0, 3.0, 'juliao'), ('comercio', 'W', -583.1, -596.7, 157.1, 3.4, 'comercio'),
          # east side: parts/madalena goes on from x 198, and from x 184.15 with the stairs of Santa Justa
          ('justa_e', 'E', -191.3, -197.1, 184.75, 0, 'justa'), ('conceicao_e', 'E', -498.6, -507.5, 198.0, 3.0, 'conceicao'), ('juliao_e', 'E', -540.9, -549.9, 198.0, 3.0, 'juliao'), ('comercio_e', 'E', -583.3, -596.9, 198.0, 3.4, 'comercio')]
END = [(164.0, -643.6), (177.0, -647.6), (213.0, -657.6)]          # border with parts/cebolas (their place.json); the pavement along the south front of 96315906 is ours
line = lambda y: float(np.interp(-y, _Y, _Z)) - .035 * max(0., 1 - (NORTH - y) / 12)      # height of the roadway; at Figueira 1.365 as theirs
def road(x, y):
    """Height of the roadway at any point: along the street the smooth laser line, in a side street its own profile; what the street's slope adds at the corner fades within 8 m"""
    a, b = west(y), east(y)
    if a <= x <= b: return line(y)
    if y < -640.4: return line(y) if x < a else -6.17 - STEP - .008 * (x - 177)      # both corners at Rua da Alfândega, along their pavement
    out = a - x if x < a else x - b; m = min((q for q in MOUTHS if q[1] == ('W' if x < a else 'E')), key=lambda q: max(q[3] - y, y - q[2], 0)); mid = (m[2] + m[3]) / 2; P = np.array(_F['cross'][m[6]]); at = lambda v: float(np.interp(v, P[:, 0], P[:, 1]))
    side = line(mid) + at(x) - at(a if x < a else b); t = min(1., out / 8); return side + (line(y) - line(mid)) * (1 - t * t * (3 - 2 * t))
def pave(x, y):
    """Height of the pavement: a kerb above the road; before the stairs of Santa Justa it rises to the first step (3.23, x 184.15) and runs on under it, because parts/madalena's outline, and with it their floor for walking, only begins at x 184.4 to 184.6"""
    z = road(x, y) + STEP; return z if not (x < 190 and -197.4 < y < -191.0) else z + (3.205 - z) * min(1., max(0., (x - 183.1) / 1.0))
def tracks(step=1.5):
    """Middle lines of the tram tracks: the map's, with round corners, on Figueira's own line at the seam (x 179.585, theirs ends at y -118.0) and on the map's own line at the south end, where parts/cebolas goes on"""
    from shapely.geometry import LineString, box
    out = []
    for l in json.loads((HERE / 'data/tracks.json').read_text())['tram']:
        g = LineString(l).intersection(box(150, -646.2, 205, -118.0))
        for l in getattr(g, 'geoms', [g]):
            if l.geom_type != 'LineString' or l.length < 3: continue
            P = np.array([l.interpolate(t).coords[0] for t in np.linspace(0, l.length, max(3, int(l.length / step) + 1))]); raw = P.copy()
            for _ in range(3): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
            if P[:, 1].min() < -630: k = np.clip((-639 - raw[:, 1]) / 3, 0, 1)[:, None]; P = P * (1 - k) + raw * k
            i = int(P[:, 1].argmax())
            if P[i, 1] > -119: k = np.clip((P[:, 1] + 150) / 32, 0, 1); P[:, 0] += (179.585 - P[i, 0]) * k * k * (3 - 2 * k)
            out.append(P)
    return out
if __name__ == '__main__':
    assert abs(line(NORTH) - 1.365) < .02 and abs(kw(NORTH) - 175.98) < .01 and abs(ke(NORTH) - 183.23) < .01, (line(NORTH), kw(NORTH), ke(NORTH))
    s = max(abs(line(y) - line(y - 1)) for y in range(-119, -640, -1)); print(f'steepest {100 * s:.1f} %, roadway {min(ke(y) - kw(y) for y in range(-119, -640, -1)):.2f} to {max(ke(y) - kw(y) for y in range(-119, -640, -1)):.2f} m'); assert s < .05
    for m in MOUTHS:
        y = (m[2] + m[3]) / 2; a = west(y) if m[1] == 'W' else east(y); xs = np.linspace(a, m[4], 30); z = [road(x, y) for x in xs]; k = max(abs(p - q) for p, q in zip(z, z[1:])) / abs(xs[1] - xs[0]); print(f'{m[0]:12} {m[1]} from {z[0]:6.2f} to {z[-1]:6.2f}, steepest {100 * k:.0f} %')
