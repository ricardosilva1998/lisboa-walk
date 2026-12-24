# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our own ways for tools/waysout.mjs (the map knows no way through the hall or along the river side): waysout.json. Again after new walls: uv run -q --with numpy --with 'shapely>=2.1' --with scikit-image python parts/sul_sueste/ways.py"""
import json, pathlib, numpy as np, shapely
from skimage.graph import route_through_array
HERE = pathlib.Path(__file__).resolve().parent; P = lambda n: json.loads((HERE / n).read_text()); w = P('data/walk.json'); q = .2; x0, y0, x1, y1 = 100, -930, 362, -800
solid = shapely.union_all([shapely.LineString([v[:2], v[2:4]]).buffer(.3) for v in w['walls']] + [shapely.Point(v[:2]).buffer(v[2] + .3) for v in w['posts']]); shapely.prepare(solid)
own = shapely.Polygon(P('place.json')['outline']).buffer(-.3); X, Y = np.meshgrid(np.arange(x0, x1, q), np.arange(y0, y1, q)); shapely.prepare(own)
room = np.where(shapely.contains_xy(own, X, Y), shapely.distance(solid, shapely.points(X, Y)), 0); fee = lambda least: np.where(room > least, 1 + 2 * np.clip(1.5 - room, 0, 1), -1); cost = fee(.6)      # the test also walks 0.5 m to each side
def at(p):      # the nearest spot with room
    d = np.where(cost > 0, np.hypot(X - p[0], Y - p[1]), np.inf); k = np.unravel_index(d.argmin(), d.shape); assert d[k] < 3, (p, d[k]); return tuple(int(v) for v in k)
go = {'through the hall, city side': ((191, -850), (197, -889)), 'through the hall, river side': ((197, -889), (197, -912)), 'west gate to the river side': ((150, -880), (130, -912)), 'along the river edge': ((114, -905), (215, -915)), 'past the terminal to the dock': ((197, -866), (346, -866)),
      'dock to Campo das Cebolas side': ((346, -866), (329, -825)), 'forecourt to Praca do Comercio side': ((170, -855), (112, -828))}
out = []
for n, (a, b) in go.items():
    if 'hall' in n: cost = fee(.1)      # the doors are narrower
    cells, total = route_through_array(cost, at(a), at(b), fully_connected=True, geometric=True); l = shapely.LineString([(x0 + c * q, y0 + r * q) for r, c in cells])
    s = l.simplify(.3); narrow = shapely.distance(s, solid)
    if narrow < .5: s = l.simplify(.05); narrow = shapely.distance(s, solid)
    cost = fee(.6); s = s.segmentize(40)      # the test gives up after 90 m of one straight piece
    print(f'{n}: {s.length:.0f} m, {len(s.coords)} points, nearest wall or post {narrow:.2f} m beyond the walker'); out.append({'name': n, 'path': [[round(float(v), 2) for v in p] for p in s.coords]})
(HERE / 'waysout.json').write_text('[\n' + ',\n'.join('  ' + json.dumps(o) for o in out) + '\n]\n')
