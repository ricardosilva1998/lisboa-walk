# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""place.json and walls.json from the sizes of build.py: the outline (0.3 m inside the walls, so that the city's street runs under them; the garden is inside it), what you bump into, the floor of the closed yards.
python3 parts/cordoaria/place.py"""
import json, math, pathlib
HERE = pathlib.Path(__file__).resolve().parent; K = json.loads((HERE/'cameras.json').read_text())['measures']; D, H, C = K['D'], K['h'], K['c']; a = math.radians(-6.45); VN = K['nv']; A, B = D + H, D - H; W = K['wW']
out = lambda u, v: [round(-4759.98 + u*math.cos(a) - v*math.sin(a), 3), round(-359.66 + u*math.sin(a) + v*math.cos(a), 3)]
# outer walls against the clock; the garden towards Rua da Junqueira (u -14.5 to 14) is open and stays the city's
P = [(-A, K['vp']), (-B, K['vp']), (-B, K['vw']), (-C, K['vw']), (-C, K['vc']), (C, K['vc']), (C, K['vw']), (B, K['vw']), (B, K['vp']), (A, K['vp']), (A, VN), (14, VN), (14, 36.9), (C, 36.9), (C, 37.4), (-C, 37.4), (-C, 36.9), (-14.5, 36.9), (-14.5, VN), (W, VN), (W, 36.3), (-A, 36.3)]
area = lambda p: sum(x*w - z*y for (x, y), (z, w) in zip(p, p[1:] + p[:1]))/2
def inset(p, d):
    r = []
    for i, (x, y) in enumerate(p): (a, b), (c, e) = p[i - 1], p[(i + 1) % len(p)]; n = [((s - q)/math.hypot(r_ - w, s - q), -(r_ - w)/math.hypot(r_ - w, s - q)) for w, q, r_, s in ((a, b, x, y), (x, y, c, e))]; r.append((x - d*sum(k[0] for k in n), y - d*sum(k[1] for k in n)))      # all corners are square
    return r
Q = inset(P, .3); assert abs(area(P) - area(Q) - .3*sum(math.dist(p, q) for p, q in zip(P, P[1:] + P[:1]))) < 2, 'the outline must lie inside the walls'
walls = [[*out(*q), *out(*p), -8, 2] for p, q in zip(P, P[1:] + P[:1])]                                      # backwards: the free side is on the left
posts = [[*out(93 + s*x, K['sf'] + .2), .5, -8, -1.6] for x in (K['so'], K['si']) for s in (-1, 1)]          # columns of the naval house
(HERE/'place.json').write_text(json.dumps(dict(name='Cordoaria Nacional', add='addCordoaria', outline=[out(*q) for q in inset([p for p in P if not (abs(p[0]) <= 14.5 and p[1] >= 36)], .3)], hide=[], noCars=[])))
(HERE/'walls.json').write_text(json.dumps(dict(walls=walls, posts=posts, yards=[[-B, -C, 13.8, 22.8], [C, B, 13.8, 22.8], [W + .1, -14.6, 36.2, VN - .1], [14.1, A - .1, 36.2, VN - .1]])))
print(len(walls), 'walls', len(posts), 'posts', round(area(P)), 'm2')
